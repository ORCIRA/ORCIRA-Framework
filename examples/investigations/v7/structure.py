"""Check a Core extension and replay the 40 draft.6 compact navigation maps.

Usage: python3 -B structure.py PARENT_DEFINITION CANDIDATE_DEFINITION OUTPUT_DIR
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import csv
import json
import sys

PREFIX = 'urn:orcira:core:'
ANSWERS = ('yes', 'no', 'unknown')
ROLES = {
    'matching-record': {'primary-match', 'independent-match', 'restored-event-match'},
    'validated-event': {'primary-validation', 'independent-validation',
                        'restored-provenance', 'restored-corroboration'},
}
FIELDS = ('id', 'source', 'answer', 'target', 'scope', 'retainBindings', 'optionsBefore',
          'optionsAfter', 'onCycle', 'previouslyReachable')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def short(identifier):
    require(identifier.startswith(PREFIX) and len(identifier) > len(PREFIX), f'Invalid Core ID {identifier}')
    return identifier[len(PREFIX):]


def walk(adj, seeds):
    pending = list(seeds)
    seen = set()
    while pending:
        q = pending.pop()
        if q not in seen:
            seen.add(q)
            pending.extend(adj[q] - seen)
    return seen


class Graph:
    def __init__(self, path):
        raw = path.read_bytes()
        g = json.loads(raw)
        self.pin = dict(version=g['version'], sha256=sha256(raw).hexdigest())
        self.parent = g['metadata']['derivedFrom']
        self.identity = g['id']
        modes = g['metadata']['entryModes']
        require(all(modes[mode].strip() for mode in ('fresh', 'resume')), 'Missing entry labels')
        self.entries = set(map(short, g['entryQuestionIds']))
        require(len(self.entries) == len(g['entryQuestionIds']), 'Duplicate entry')
        self.needs, self.provides, self.fresh = {}, {}, set()
        parameters = {}
        for question in g['questions']:
            q = short(question['id'])
            require(q not in self.needs, f'Duplicate question {q}')
            m = question['metadata']
            parameters[q] = question['parameters']
            shape = (m['domain'], tuple(sorted(p['bindsTo'] for p in parameters[q].values())))
            rule = (m.get('source', {}).get('references') or [{}])[0].get('rule', q)
            self.provides[q] = {(shape, role) for role in ROLES if rule in ROLES[role]}
            needs = m.get('resumePrerequisites', [])
            require(isinstance(needs, list) and len(set(needs)) == len(needs) and set(needs) <= ROLES.keys(),
                    f'Invalid prerequisites at {q}')
            self.needs[q] = {(shape, role) for role in needs}
            if q in self.entries:
                mode = 'resume' if needs else 'fresh'
                require(m.get('entryMode', mode) == mode, f'Incorrect entry mode at {q}')
                if not needs:
                    self.fresh.add(q)
            else:
                require(not needs, f'Resume prerequisites on non-entry {q}')
        require(self.entries <= self.needs.keys(), 'Unknown entry question')

        adj = {q: set() for q in self.needs}
        self.edges, self.guards, self.options = {}, {}, Counter()
        for t in g['transitions']:
            k = short(t['id'])
            a, s, b = short(t['sourceQuestionId']), t['guardOutcome'], short(t['targetQuestionId'])
            require(k not in self.edges and k not in adj, f'Duplicate ID {k}')
            require(a in adj and b in adj and s in ANSWERS, f'Invalid arrow {k}')
            require((a, s, b) not in self.guards, f'Duplicate arrow {a} {s} {b}')
            meta = t['metadata']
            require(meta['scopeRule'] in ('same-event', 'linked-scope'), f'Invalid scope at {k}')
            carry = meta.get('retainBindings', [])
            require(isinstance(carry, list) and len(carry) == len(set(carry)) and
                    all(p in parameters[a] and parameters[a][p] == parameters[b].get(p) for p in carry),
                    f'Invalid retained bindings at {k}')
            if 'requiresIndependentMatch' in meta:
                require(short(meta['requiresIndependentMatch']) in adj, f'Unknown prior match at {k}')
            self.edges[k] = a, s, b
            self.guards[a, s, b] = meta
            self.options[a, s] += 1
            adj[a].add(b)

        # A resume cannot create its own proof. Use the same domain, bindings
        # and provider roles as draft.6 impact.py, starting with fresh entries.
        reachable = walk(adj, self.fresh)
        fresh_only = len(reachable)
        while True:
            facts = set().union(*(self.provides[q] for q in reachable))
            eligible = {q for q in self.entries if self.needs[q] <= facts}
            if eligible <= reachable:
                break
            reachable.update(walk(adj, eligible - reachable))
        require(eligible == self.entries, f'Unavailable resumes {sorted(self.entries - eligible)}')
        require(reachable == adj.keys(), f'Unreachable questions {sorted(adj.keys() - reachable)}')

        # Start one arrow out so a return to the seed is a real directed cycle.
        reach = {q: walk(adj, adj[q]) for q in adj}
        self.cycles = {k for k, (a, _, b) in self.edges.items() if a in reach[b]}
        self.pairs = {(a, b) for a in adj for b in reach[a] if a != b}
        self.cyclic = {q for q in adj if q in reach[q]}
        self.stats = dict(**self.pin, questions=len(adj), arrows=len(self.edges),
            freshEntries=len(self.fresh), resumeEntries=len(self.entries - self.fresh),
            reachableWithoutResume=fresh_only, reachableQuestions=len(reachable),
            directedPairs=len(self.pairs), cyclicQuestions=len(self.cyclic),
            cyclicArrows=len(self.cycles), branchPoints=sum(n > 1 for n in self.options.values()),
            multiTargetSelections=sum(2**n - n - 1 for n in self.options.values()))


def replay(folder, graph):
    files = sorted(folder.glob('*.json'))
    require([p.stem for p in files] == list('ABCD'), 'Expected four draft.6 investigators')
    return replay_files(files, graph, 'K')


def replay_files(files, graph, prefix):
    counts = Counter()
    for file in files:
        cases = json.loads(file.read_bytes())
        require(sorted(c['id'] for c in cases) == [f'{prefix}{i:02}' for i in range(1, 11)],
                f'Expected the ten {prefix} packets in {file.name}')
        for case in cases:
            steps = case['steps']
            require(steps, f'Empty map {file.name} {case["id"]}')
            counts['paths'] += 1
            for n, step in enumerate(steps, 1):
                where = f'{file.name} {case["id"]} visit {n}'
                q, p, deps = step['q'], step['from'], step['deps']
                require(q in graph.needs and step['a'] in ANSWERS, f'Invalid question or answer at {where}')
                require(type(p) is int and 0 <= p < n, f'Invalid parent at {where}')
                require(isinstance(deps, list) and all(type(d) is int and 0 < d < n for d in deps)
                        and len(deps) == len(set(deps)), f'Invalid dependencies at {where}')
                yes = {steps[d-1]['q'] for d in deps if steps[d-1]['a'] == 'yes'}
                counts['visits'] += 1
                counts['dependencies'] += len(deps)
                if p == 0:
                    require(q in graph.entries, f'Unavailable entry at {where}')
                    facts = set().union(*(graph.provides[d] for d in yes))
                    require(graph.needs[q] <= facts, f'Missing resume proof at {where}')
                    counts['fresh' if q in graph.fresh else 'resume'] += 1
                else:
                    source = steps[p-1]
                    triple = source['q'], source['a'], q
                    require(triple in graph.guards, f'No arrow for {triple} at {where}')
                    prior = graph.guards[triple].get('requiresIndependentMatch')
                    require(not prior or short(prior) in yes, f'Missing independent match at {where}')
                    counts['arrows'] += 1
                    counts[source['a']] += 1
    return dict(paths=counts['paths'], visits=counts['visits'], dependencies=counts['dependencies'],
                freshEntries=counts['fresh'], resumeEntries=counts['resume'], arrows=counts['arrows'],
                byParentAnswer={answer: counts[answer] for answer in ANSWERS})


def compare(parent, candidate, replay_maps=replay):
    old, new = Graph(parent), Graph(candidate)
    require(old.identity == new.identity and new.parent == old.pin and old.pin['version'] != new.pin['version'],
            'Candidate must extend the exact parent definition under a new version')
    require(old.needs.keys() <= new.needs.keys(), 'Removed questions')
    require(old.entries <= new.entries, 'Removed entries')
    for q in sorted(old.entries):
        require(old.needs[q] == new.needs[q], f'Changed entry prerequisites at {q}')
    for k, triple in old.edges.items():
        require(new.edges.get(k) == triple, f'Removed or changed arrow {k}')
        require(new.guards[triple] == old.guards[triple], f'Changed arrow metadata at {k}')

    rows = []
    for k in sorted(new.edges.keys() - old.edges.keys()):
        a, s, b = new.edges[k]
        metadata = new.guards[a, s, b]
        prior = a in old.cyclic if a == b else (a, b) in old.pairs
        rows.append((k, a, s, b, metadata['scopeRule'], ' '.join(metadata.get('retainBindings', [])),
                     old.options[a, s], new.options[a, s], int(k in new.cycles), int(prior)))
    gained = new.pairs - old.pairs
    delta = dict(questions=len(new.needs) - len(old.needs), arrows=len(rows),
        directedPairs=len(gained), betweenExistingQuestions=sum(a in old.needs and b in old.needs for a, b in gained),
        cyclicQuestions=len(new.cyclic - old.cyclic), newlyCyclic=sorted(new.cyclic - old.cyclic),
        addedArrowsOnCycles=len(new.cycles - old.edges.keys()),
        existingArrowsNewlyOnCycles=len((new.cycles & old.edges.keys()) - old.cycles),
        newBranchPoints=sum(old.options[k] < 2 <= n for k, n in new.options.items()),
        widenedBranchPoints=sum(2 <= old.options[k] < n for k, n in new.options.items()),
        multiTargetSelections=new.stats['multiTargetSelections'] - old.stats['multiTargetSelections'])
    folder = parent.parent.parent / 'trial/observations/blind'
    return dict(parent=old.stats, candidate=new.stats, gained=delta, compactPaths=replay_maps(folder, new),
        notes=['Directed pairs exclude self pairs. A cycle requires at least one arrow.',
               'An entry is fresh unless it declares resume prerequisites. Resumes require prior matching proof.',
               'A branch point offers multiple targets for one answer. Selections count subsets of at least two.',
               'Reach is an upper bound across hypothetical histories. Compact paths test navigation and declared proof order only.']), rows


def main(parent, candidate, output, replay_maps=replay):
    result, rows = compare(parent, candidate, replay_maps)
    output.mkdir(parents=True, exist_ok=True)
    with (output / 'added-arrows.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(FIELDS)
        writer.writerows(rows)
    data = json.dumps(result, indent=2) + '\n'
    (output / 'structure.json').write_text(data, encoding='utf-8')
    print(data, end='')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    try:
        main(*map(Path, sys.argv[1:]))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise SystemExit(f'Structural check failed: {exc}') from exc
