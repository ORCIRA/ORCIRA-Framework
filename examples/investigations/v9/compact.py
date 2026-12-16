"""Replay archived compact routes only. Usage: python3 -B compact.py OUTDIR"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from v7.structure import ANSWERS, Graph, require, short

PIN = '6c45301d40c8e19998b8bb4a45b6012e9aa5f17fed4ad63b48dcd328c7ebc89b'
# Cohort, expected files, packet prefix, packet count, SHA-256 of submission manifest.
SOURCES = [
    ('v6/trial', 'ABCD', 'K', 10, 'b1dfb6be063caef808ddebcc5d6c9fe50caae1a406f78967ede128e199f1900a'),
    ('v7/trial', 'ABCDEFGH', 'N', 10, 'ced004a8f7f71e500d6046785b39c69c197c8035a87d6df2538077d634eb5392'),
    ('v8/trial', 'ABCDEFGH', 'P', 12, '92bec2c98e6bd8ea71c0b0a355f6d380aedb06714ac4c978256ca1a7fbf03e16'),
    ('v8/holdout', 'JKLMNP', 'T', 6, '6a2aa82728a263771bbf6870b58e8edf7f026890ae15075650d7e37176869bd1'),
    ('v8r1/trial', 'ABCDEFGH', 'P', 12, '75b75a87e847c11bffeddc6c421bd02afe67714272ba6bb8123cf9ae388b53a5'),
    ('handoff81', 'A1 A2 J1 J2 S1 S2'.split(), 'D', 6, 'c09a2d8014f3245291830926003667db61ffd95bc3a2cfbc9d56a29aa4016af6'),
]
BLOCKED = ('handoff81', 'A1', 'D03')
METRICS = ('maps', 'passed', 'failed', 'visits', 'validVisits', 'dependencies', 'freshEntries',
           'resumeEntries', 'arrows', 'independentMatches', 'aliasedVisits', 'chainReturns', 'branchVisits')


def submissions():
    for cohort, authors, prefix, size, pin in SOURCES:
        folder = ROOT / cohort / 'observations'
        manifest = folder / 'submissions.sha256'
        if cohort == 'v6/trial':
            folder = folder / 'blind'
            manifest = ROOT / cohort / 'inputs/submissions.sha256'
        elif cohort == 'handoff81':
            manifest = folder / 'SHA256SUMS'
        raw = manifest.read_bytes()
        require(sha256(raw).hexdigest() == pin, f'Manifest changed in {cohort}')
        # The v6 manifest uses original relative paths. Read only the archived basenames.
        expected = sorted((Path(name).name, digest) for digest, name in
                          (line.split() for line in raw.decode().splitlines()))
        files = sorted(folder.glob('*.json'))
        require([p.stem for p in files] == list(authors) and [p.name for p in files] ==
                [name for name, _ in expected], f'Wrong file set in {cohort}')
        for path, (_, digest) in zip(files, expected):
            data = path.read_bytes()
            require(sha256(data).hexdigest() == digest, f'Changed submission {path}')
            records = json.loads(data)
            numbers = range(1, size + 1)
            if cohort == 'handoff81':  # Author 1 handled odd packets, author 2 even.
                numbers = range(int(path.stem[-1]), size + 1, 2)
            require([r['id'] for r in records] == [f'{prefix}{n:02}' for n in numbers],
                    f'Wrong packets in {path}')
            for record in records:
                key = cohort, path.stem, record['id']
                require(record['steps'], f'Empty map {key}')
                if key == BLOCKED:
                    require(record['findings'][7]['via'] == [], 'Expected archived D03 F8 without a step')
                yield key, record['steps']


def metrics(counts):
    return {**{k: counts[k] for k in METRICS},
            'byParentAnswer': {a: counts[a] for a in ANSWERS}}


class Replay(Graph):
    def __init__(self, path):
        super().__init__(path)
        self.aliases = json.loads(path.read_bytes())['metadata']['questionAliases']
        require(not self.needs.keys() & self.aliases.keys(), 'Alias shadows a current question')
        for alias in self.aliases:
            q, seen = alias, set()
            while q in self.aliases:
                require(q not in seen, f'Cyclic alias {alias}')
                seen.add(q)
                q = self.aliases[q]
            require(q in self.needs, f'Unresolved question alias {alias}')
            self.aliases[alias] = q
        self.edge_id = {move: key for key, move in self.edges.items()}
        self.nodes, self.arrows = Counter(), Counter()
        self.errors, self.cohorts = Counter(), defaultdict(Counter)

    def replay(self, cohort, steps):
        counts = Counter(maps=1, visits=len(steps))
        errors, chains, children = [], {0: ()}, Counter()
        questions = [self.aliases.get(s['q'], s['q']) for s in steps]
        for n, step in enumerate(steps, 1):
            q, parent, deps = questions[n-1], step['from'], step['deps']
            faults = []
            if q not in self.needs or step['a'] not in ANSWERS:
                faults.append(f'Invalid question or answer {q}/{step["a"]}')
            if type(parent) is not int or not 0 <= parent < n:
                faults.append('Invalid parent')
            elif parent not in chains:
                faults.append('Invalid parent path')
            if not (isinstance(deps, list) and all(type(d) is int and 0 < d < n for d in deps)
                    and len(set(deps)) == len(deps)):
                faults.append('Invalid dependencies')
            else:
                counts['dependencies'] += len(deps)
                if any(d not in chains for d in deps):
                    faults.append('Invalid dependency path')

            if not faults:
                # Only earlier, explicitly cited Yes answers can prove a prerequisite.
                yes = {questions[d-1] for d in deps if steps[d-1]['a'] == 'yes'}
                if not parent:
                    if q not in self.entries:
                        faults.append(f'Unavailable entry {q}')
                    elif not self.needs[q] <= set().union(*(self.provides[k] for k in yes)):
                        faults.append(f'Missing resume proof for {q}')
                else:
                    move = questions[parent-1], steps[parent-1]['a'], q
                    if move not in self.guards:
                        faults.append('No arrow ' + ' '.join(move))
                    else:
                        prior = self.guards[move].get('requiresIndependentMatch')
                        if prior and short(prior) not in yes:
                            faults.append(f'Missing {short(prior)} for {self.edge_id[move]}')
            if faults:
                self.errors.update(faults)
                errors.extend(f'S{n} {reason}' for reason in faults)
                continue

            chains[n] = chains[parent] + (q,)
            counts['chainReturns'] += q in chains[parent]
            counts['validVisits'] += 1
            counts['aliasedVisits'] += q != step['q']
            self.nodes[q] += 1
            if parent:
                children[parent] += 1
                self.arrows[self.edge_id[move]] += 1
                counts['arrows'] += 1
                counts[move[1]] += 1
                counts['independentMatches'] += bool(prior)
            else:
                counts['freshEntries' if q in self.fresh else 'resumeEntries'] += 1

        counts['branchVisits'] = sum(k > 1 for k in children.values())
        counts['failed' if errors else 'passed'] = 1
        self.cohorts[cohort].update(counts)
        return counts, errors

    def summary(self):
        totals = sum(self.cohorts.values(), Counter())
        return dict(**self.pin, totals=metrics(totals),
                    byCohort={k: metrics(v) for k, v in self.cohorts.items()},
                    coverage=dict(nodesUsed=len(self.nodes), nodesAvailable=len(self.needs),
                                  edgesUsed=len(self.arrows), edgesAvailable=len(self.edges)),
                    errors=dict(sorted(self.errors.items())),
                    nodeCounts={k: self.nodes[k] for k in sorted(self.needs)},
                    edgeCounts={k: self.arrows[k] for k in sorted(self.edges)})


def main(output):
    baseline = Replay(ROOT / 'v8r1/shared/core.definition.json')
    require(baseline.pin['sha256'] == PIN, 'Unexpected draft.8.1 baseline')
    candidate = Replay(HERE / 'shared/core.definition.json')
    require(candidate.identity == baseline.identity and candidate.parent == baseline.pin
            and candidate.pin['version'] != baseline.pin['version'], 'Expected a new draft derived from draft.8.1')
    graphs = dict(baseline=baseline, candidate=candidate)
    rows = []
    for key, steps in submissions():
        cohort, author, packet = key
        row = dict(cohort=cohort, author=author, packet=packet, blockedHandoff=int(key == BLOCKED),
                   visits=len(steps), dependencies=sum(len(s['deps']) for s in steps))
        for name, graph in graphs.items():
            counts, errors = graph.replay(cohort, steps)
            row[name + '_passed'] = counts['passed']
            for k in METRICS[4:5] + METRICS[6:] + ANSWERS:
                row[name + '_' + k] = counts[k]
            row[name + '_errors'] = ' | '.join(errors)
        rows.append(row)
    require(len(rows) == 366, 'Expected 366 maps')
    report = dict(
        scope='Navigation and declared prior proof only. No assessment of evidence, actual bindings or record readiness.',
        counting='Only valid visits and selected parent arrows count toward coverage. Dependencies are separate. '
                 'A return repeats a question on its ancestor chain. A branch has at least two child visits.',
        blockedHandoff=dict(cohort=BLOCKED[0], author=BLOCKED[1], packet=BLOCKED[2], finding=8,
                            reason='Archived handoff blocked because F8 cites no step. Navigation retained.'),
        **{k: v.summary() for k, v in graphs.items()})
    output.mkdir(parents=True, exist_ok=True)
    with (output / 'compact.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    (output / 'compact.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    for name in graphs:
        print(name, report[name]['totals'], report[name]['coverage'], report[name]['errors'])
    if any(g.errors for g in graphs.values()):
        raise ValueError('Navigation failures recorded in compact.csv')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    try:
        main(Path(sys.argv[1]))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise SystemExit(f'Compact check failed: {exc}') from exc
