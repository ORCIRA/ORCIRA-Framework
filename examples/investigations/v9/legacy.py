"""Project 2,620 synthetic draft.5 histories. No records are repinned or re-authored.

python3 -B legacy.py OUTPUT [--expect CANDIDATE_SHA256]
Optional --rebuild CONNECTION_CHALLENGE/reproduce DRAFT8_RETEST/reproduce/selection.csv
                   CORE_QUALIFICATION/original-twenty/coverage.csv
recreates OUTPUT/legacy-input.jsonl from the original files. Otherwise use the pinned
sibling projection. Each step stores question, answer, parent visit (0 for an entry),
and context visits. Visits are one-based. Binding tokens preserve equality within
one history in sorted draft.5 parameter-name order, without carrying field values.
"""
import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
V5 = '1aacd8c89992c1caacf57a8fd785014206f138491d965f90867c9a1b3c16acb2'
V81 = '6c45301d40c8e19998b8bb4a45b6012e9aa5f17fed4ad63b48dcd328c7ebc89b'
SELECTION = 'd1d3fc3b53253ff6bc622397ef8b3855fa6ae429a3a3adc76679fdcd3d3ee722'
COVERAGE = '0c234c1c2523c06377c80f7ec8a9fb71318a626da832dfd7fd9993e7072bfe2f'
PROJECTION = '53bf3f7b0a417d3f0b559d42fa9304802d699e1cfa94d8795124cd4a25613109'
REPLAY_INPUTS = '38036c44bdc5de4b48700802f64c0843cb089799e9b47a1d4d56d67113661798'
COHORTS = {'original': 20, 'level2': 100, 'controls': 2500}
PREFIX = 'urn:orcira:core:'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def pinned(path, expected):
    raw = path.read_bytes()
    require(expected is None or digest(raw) == expected, f'Unexpected SHA-256 for {path.name}')
    return raw


def short(name):
    require(name.startswith(PREFIX), f'Unexpected namespace {name}')
    return name[len(PREFIX):]


class Graph:
    def __init__(self, folder, expected):
        data = pinned(folder / 'shared/core.definition.json', expected)
        g = json.loads(data)
        self.pin = dict(version=g['version'], sha256=digest(data))
        self.identity = g['id']
        self.meta = g['metadata']
        self.questions = {short(q['id']): q for q in g['questions']}
        self.starts = set(map(short, g['entryQuestionIds']))
        self.edges, self.matches, self.rules = {}, {}, {}
        for t in g['transitions']:
            k = short(t['id'])
            triple = short(t['sourceQuestionId']), t['guardOutcome'], short(t['targetQuestionId'])
            self.edges[k] = triple
            self.rules[k] = t.get('metadata', {})
            match = self.rules[k].get('requiresIndependentMatch')
            if match:
                self.matches[k] = short(match)
        require(len(self.edges) == len(g['transitions']) and len(self.questions) == len(g['questions']),
                'Duplicate IDs')


def project(file, source, review):
    raw = file.read_bytes()
    record = json.loads(raw)
    case = record['metadata']['caseId']
    pin, = record['definitionReferences']
    require(file.name == case + '.record.json' and pin['id'] == source.identity and
            all(pin[k] == v for k, v in source.pin.items()), f'Wrong source for {case}')
    cohort = 'original' if case.isdigit() else 'level2' if case.startswith('level-') else 'controls'
    # The input set has exactly one assessed answer and decision per visit. Store only
    # the selected parent after checking the original guard, IDs and direction.
    visits, answers, decisions, selected, steps = {}, {}, set(), {}, []
    tokens, fields = {}, []
    for e in record['entries']:
        kind, key = e['type'], e['id']
        if kind == 'QuestionInstance':
            q, origin = short(e['questionId']), e['origin']
            require(e['definitionRef'] == pin and key not in visits and
                    source.questions[q]['parameters'].keys() == e['parameterBindings'].keys(),
                    f'Unexpected bindings at {case} {key}')
            if origin['kind'] == 'entry':
                require(q in source.starts and key not in selected, f'Invalid entry in {case}')
                parent = 0
            else:
                decision, edge, parent = selected.pop(key)
                require(origin['kind'] == 'transition' and decision == origin['originDecisionId'] and
                        source.edges[edge] == (*steps[parent-1][:2], q), f'Invalid selection in {case}')
            values = e['parameterBindings']
            require(values == dict(e['subjectBindings'], window=e['timeContext']), f'Binding drift in {case}')
            fields.append([tokens.setdefault(json.dumps(values[k], sort_keys=True), len(tokens))
                           for k in sorted(values)])
            steps.append([q, None, parent, []])
            visits[key] = len(steps)
        elif kind == 'Assessment':
            n = visits[e['targetInstanceId']]
            step = steps[n-1]
            require(step[1] is None and key not in answers and
                    e['outcome'] in source.questions[step[0]]['assessmentCriteria'], f'Invalid answer in {case}')
            step[1] = e['outcome']
            for ref in e['inputs']:
                if ref['entryId'] in answers:
                    p = answers[ref['entryId']]
                    require(p < n and ref['role'] == 'context', f'Unexpected premise in {case}')
                    step[3].append(p)
            answers[key] = n
        elif kind == 'Decision':
            n = visits[e['targetInstanceId']]
            require(n not in decisions and answers[e['selectedAssessmentId']] == n, f'Wrong decision in {case}')
            decisions.add(n)
            for link in e.get('selections', []):
                dest = link['targetInstanceId']
                require(dest not in visits and dest not in selected, f'Repeated target in {case}')
                selected[dest] = key, short(link['transitionId']), n
    require(not selected and len(decisions) == len(steps), f'Incomplete route in {case}')
    row = dict(case=case, cohort=cohort, sha256=digest(raw), steps=steps, bindings=fields)
    gaps = record['metadata']['gaps']
    if cohort == 'original':
        rows = review[case]
        require(len(rows) == len(gaps), f'Prior review mismatch in {case}')
        row['priorChecks'] = []
        for i, r in enumerate(rows):
            ids = list(map(int, r['steps'].split()))
            require(int(r['gap']) == i+1 and gaps[i]['need'] == r['question'] and
                    [steps[n-1][1] for n in ids] == r['outcomes'].split(), f'Prior outcome mismatch in {case}')
            row['priorChecks'].append([r['previous'], ids])
    if cohort == 'level2':
        row['priorScopeFlag'] = any('core gap:' in g['why'].lower() for g in gaps)
    return row


def rebuild(root, selection, coverage, source):
    records = list(csv.DictReader(io.StringIO(pinned(selection, SELECTION).decode())))
    review = defaultdict(list)
    for r in csv.DictReader(io.StringIO(pinned(coverage, COVERAGE).decode())):
        review[r['case']].append(r)
    rows = [project(p, source, review) for p in sorted(root.rglob('*.record.json'))]
    require([(r['case'], r['sha256']) for r in records] == [(r['case'], r['sha256']) for r in rows],
            'Archive differs from the selected histories')
    return ''.join(json.dumps(row, separators=(',', ':')) + '\n' for row in rows).encode()


def table(rows, columns=None):
    f = io.StringIO(newline='')
    writer = csv.DictWriter(f, fieldnames=columns or list(rows[0]), restval=0)
    writer.writeheader()
    writer.writerows(rows)
    return f.getvalue().encode()


def audit(rows, source, parent, graph, out):
    require(graph.pin['version'] == '4.0.0-draft.9' and graph.meta['derivedFrom'] == parent.pin and
            source.identity == parent.identity == graph.identity, 'Unexpected definition lineage')
    aliases = graph.meta['questionAliases']
    removed = parent.questions.keys() - graph.questions.keys()
    require(not any('plan' in (a, b) for a, _, b in graph.edges.values()), 'Plan arrow survived')
    require(len(removed) == 10 and 'plan' in removed and 'plan' not in aliases and
            all(aliases[k] in graph.questions for k in removed - {'plan'}), 'Unexpected retirement')
    prior = HERE.parent / 'v6/trial/inputs'
    raw = [(prior / f'{key}.json').read_bytes() for key in ('parents', 'level', 'old', 'matches')]
    require(digest(b''.join(raw)) == REPLAY_INPUTS, 'Prior replay sources differ')
    parents, level, originals, searches = map(json.loads, raw)
    fixes = {(a['case'], a['step'], a['field']): a['kind'] for a in level + originals}
    matches = {(a['case'], a['step']) for a in searches}
    require(Counter(r['cohort'] for r in rows) == COHORTS and len({r['case'] for r in rows}) == len(rows),
            'Incomplete or repeated cohort')
    # All selected draft.5 arrow IDs are canonical. The rebuild verifies these IDs
    # on the original decisions. The historical comparison uses no new proof.
    cases, exceptions, old = [], [], []
    totals, hist, current = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    plan, gaps, changes = Counter(), Counter(), Counter()
    redirects = {m['replaces'] for m in parent.rules.values() if 'replaces' in m}
    require(redirects <= source.edges.keys() - parent.edges.keys(), 'Unexpected prior substitutions')
    question_diff = {}
    for q in sorted(parent.questions.keys() - {'plan'}):
        before, after = parent.questions[q], graph.questions[aliases.get(q, q)]
        question_diff[q] = {k: int(before.get(k) != after.get(k)) for k in
                            ('prompt', 'proposition', 'assessmentCriteria', 'applicabilityCriteria',
                             'evidenceRequirements', 'parameters')}
        question_diff[q]['usage'] = int(before['metadata'].get('usage') != after['metadata'].get('usage'))
    for row in rows:
        cid, group, steps = row['case'], row['cohort'], row['steps']
        case = dict(case=cid, sha256=row['sha256'])
        stats = Counter(records=1, sourceVisits=len(steps))
        original = Counter()
        bindings = [dict(zip(sorted(source.questions[step[0]]['parameters']), tokens, strict=True))
                    for step, tokens in zip(steps, row['bindings'], strict=True)]
        for n, (q, answer, p, deps) in enumerate(steps, 1):
            triple = (*steps[p-1][:2], q) if p else None
            edge = '-'.join(triple) if p else ''
            where = f'{cid} visit {n}'
            require(source.edges.get(edge) == triple if p else q in source.starts, where)
            stats['sourceArrows'] += bool(p)
            stats['earlierRedirectsSelected'] += edge in redirects
            if q not in parent.questions:
                refs = source.questions[q]['metadata']['source']['references']
                rule = (refs or [{}])[0].get('rule', q)
                if rule == 'refuted-stop':
                    require(p and triple[1] == 'no', where)
                    original['negativeRetainedInRecord'] += 1
                    stats['laterNegativeReviews'] += 1
                    exceptions.append((cid, n, q, edge, answer, 'later review', p))
                else:
                    require(rule in {'unresolved-stop', 'findings-stop', 'handoff', 'restored-retention'}, where)
                    stats['recordVisits'] += 1
                    stats['recordArrows'] += bool(p)
                    for d in deps:
                        if steps[d-1][0] == 'plan':
                            stats['recordReadsPlan'] += 1
                            exceptions.append((cid, n, q, edge, answer, 'record cites plan', d))
                continue
            # The 48 draft.6 search-first substitutions have no selected predecessors
            # in these histories. Fail if any missing route would need an invented hop.
            require(parent.edges.get(edge) == triple if p else q in parent.starts, where)
            original['visits'] += 1
            original['arrows' if p else 'starts'] += 1
            for d in deps:
                if steps[d-1][0] not in parent.questions:
                    original['recordContext'] += 1
                    stats['recordContext'] += 1
                    exceptions.append((cid, n, q, edge, answer, 'cites archived '+steps[d-1][0], d))
            missing = parent.questions[q]['parameters'].keys() - source.questions[q]['parameters'].keys()
            original['needsBindings'] += bool(missing)
            original['needsIndependentMatchReview'] += edge in parent.matches
            require(((cid, n) in matches) == (edge in parent.matches), where)
            for k in sorted(missing):
                kind = fixes[cid, n, k]
                stats['earlierFields'] += 1
                stats['earlierDescriptions'] += kind == 'description'
            for key in (group, 'combined'):
                hist[key]['question', q] += 1
                if p:
                    hist[key]['arrow', edge] += 1
            if q == 'plan':
                plan[edge] += 1
                stats['planVisits'] += 1
                stats['planFields'] += len(missing)
                exceptions.append((cid, n, q, edge, answer, 'response plan outside graph', p))
                continue
            canonical = aliases.get(q, q)
            mapped = graph.meta['transitionAliases'].get(edge, edge)
            target = graph.questions[canonical]
            require(target['parameters'] == parent.questions[q]['parameters'] and
                    answer in target['assessmentCriteria'], where)
            if p:
                a, guard, _ = triple
                require(graph.edges.get(mapped) == (aliases.get(a, a), guard, canonical) and
                        graph.matches.get(mapped) == parent.matches.get(edge), where)
                policy = graph.rules[mapped]
                left, right = bindings[p-1], bindings[n-1]
                if policy.get('resourcePath') and left.get('resourceId') != right.get('resourceId'):
                    stats['resourcePathReview'] += 1
                    exceptions.append((cid, n, q, edge, answer, 'different resource needs a documented link', p))
                same_event = policy['scopeRule'] == 'same-event'
                keys = sorted(target['parameters']) if same_event else policy.get('retainBindings', [])
                if same_event:
                    require(graph.questions[aliases.get(a, a)]['parameters'] == target['parameters'], where)
                pairs = [(k, k) for k in keys] + list(policy.get('bindingMap', {}).items())
                for x, y in pairs:
                    if x not in left or y not in right:
                        issue = 'missingCarry'
                    elif left[x] != right[y]:
                        issue = 'sameEventConflict' if same_event else 'linkedScopeConflict'
                        stats['conflictingFields'] += 1
                    else:
                        continue
                    stats[issue] += 1
                    exceptions.append((cid, n, q, edge, answer, f'{issue} {x} to {y}', p))
            else:
                require(canonical in graph.starts and not target['metadata'].get('resumePrerequisites'), where)
            require(all(steps[d-1][0] != 'plan' for d in deps), where)
            for key in (group, 'combined'):
                current[key]['question', canonical] += 1
                if p:
                    current[key]['arrow', mapped] += 1
            stats['visits'] += 1
            stats['arrows' if p else 'starts'] += 1
            stats['unknowns'] += answer == 'unknown'
            stats['aliasesUsed'] += canonical != q or mapped != edge
            stats['missingFields'] += len(missing)
            stats['visitsMissingFields'] += bool(missing)
            stats['independentMatchReview'] += mapped in graph.matches
            if missing:
                exceptions.append((cid, n, q, edge, answer, 'missing '+' '.join(sorted(missing)), ''))
            if mapped in graph.matches:
                exceptions.append((cid, n, q, edge, answer, 'requires earlier '+graph.matches[mapped], ''))
            diff = question_diff[q]
            stats['promptChanges'] += diff['prompt']
            stats['usageChanges'] += diff['usage']
            if diff['proposition'] or diff['assessmentCriteria']:
                changes[canonical] += 1
                stats['reconsiderAnswer'] += 1
                exceptions.append((cid, n, q, edge, answer, 'proposition or criteria changed', ''))
        stats['earlierReviewCases'] = int(bool(original['needsBindings'] or original['needsIndependentMatchReview']))
        stats['remainingReviewCases'] = int(bool(stats['visitsMissingFields'] or stats['independentMatchReview']))
        stats['fieldReviewCases'] = int(bool(stats['visitsMissingFields']))
        stats['fieldAndMatchCases'] = int(bool(stats['visitsMissingFields'] and stats['independentMatchReview']))
        stats['planCases'] = int(bool(stats['planVisits']))
        stats['conflictCases'] = int(bool(stats['conflictingFields']))
        stats['predicateCases'] = int(bool(stats['reconsiderAnswer']))
        stats['resourcePathCases'] = int(bool(stats['resourcePathReview']))
        stats['promptCases'] = int(bool(stats['promptChanges']))
        stats['flaggedCases'] = int(any(stats[k] for k in ('remainingReviewCases', 'predicateCases',
                                                          'conflictCases', 'resourcePathCases')))
        if not stats['earlierReviewCases']:
            stats['flaggedOutsideReplay'] = stats['flaggedCases']
            stats['conflictCasesOutsideReplay'] = stats['conflictCases']
            stats['resourcePathCasesOutsideReplay'] = stats['resourcePathCases']
            stats['predicateCasesOutsideReplay'] = stats['predicateCases']
        stats['priorScopeFlags'] = int(row.get('priorScopeFlag', False))
        for status, ids in row.get('priorChecks', []):
            gaps[status] += 1
            stats['prior'+status.title()+'Checks'] += 1
            require(all(steps[j-1][0] in parent.questions and steps[j-1][0] != 'plan' for j in ids), cid)
        require(stats['visits'] == stats['starts'] + stats['arrows'] == original['visits'] - stats['planVisits'], cid)
        old.append(dict(**case, **{k: original[k] for k in SELECTION_FIELDS[2:]}))
        cases.append(dict(**case, cohort=group, **stats))
        for key in (group, 'combined'):
            totals[key].update(stats)
    require(digest(table(old, SELECTION_FIELDS)) == SELECTION, 'Prior comparison drift')
    require({r['case']: r['sha256'] for r in cases if r['earlierReviewCases']} == parents,
            'Prior 47 simulations differ')
    require(sum(plan.values()) == 5 and set(plan) == {e for e, t in parent.edges.items() if t[2] == 'plan'},
            'Unexpected plan routes')
    metrics = sorted(totals['combined'])
    groups = {}
    for key in [*COHORTS, 'combined']:
        group = {m: totals[key][m] for m in metrics}
        for kind, universe in [('question', graph.questions), ('arrow', graph.edges)]:
            group['previous'+kind.title()+'IDs'] = sum(t == kind for t, k in hist[key])
            group['previous'+kind.title()+'Visits'] = sum(v for (t, _), v in hist[key].items() if t == kind)
            used = sum(t == kind for t, k in current[key])
            group[kind+'IDs'] = used
            group['unvisited'+kind.title()+'IDs'] = len(universe) - used
        groups[key] = group
    coverage = [dict(kind=kind, id=k, **{c: current[c][kind, k] for c in groups})
                for kind, universe in [('question', graph.questions), ('arrow', graph.edges)] for k in sorted(universe)]
    semantics = [dict(question=q, candidate=aliases.get(q, q), visits=hist['combined']['question', q], **d)
                 for q, d in question_diff.items()]
    retired = {e: hist['combined']['arrow', e] for e in sorted(parent.edges.keys() - graph.edges.keys())
               if e not in graph.meta['transitionAliases']}
    result = dict(source=source.pin, parent=parent.pin, candidate=graph.pin, projectionSHA256=PROJECTION,
                  selectionSHA256=SELECTION, originalReviewSHA256=COVERAGE, groups=groups, planArrows=plan,
                  priorReviewLabels=gaps, changedPropositionOrCriteriaVisits=changes, retiredArrowSelections=retired,
                  earlierRedirects=len(redirects), replayInputsSHA256=REPLAY_INPUTS,
                  notes=['Simulated draft.5 navigation only. No evidence, scope, answer, exchange or handoff validation.',
                         'The parent comparison reproduces selection.csv. Recordkeeping and later reviews remain archived.',
                         'Earlier fields and inserted searches belong to the separate 47-case replay. None is added here.',
                         'remainingReviewCases counts only original field and search gaps after plan removal. Join to the separate replay on case and original SHA-256.',
                         'Carry checks compare archived field values only. Missing fields may also affect carries. Equality cannot establish an event or a documented link.',
                         'flaggedCases is the union of prior field/search gaps, carry conflicts, resource path reviews and changed propositions or criteria. It is not a rejection count.',
                         'Changed predicates require reassessment. Prior labels and scope flags are historical, not regraded.',
                         'Coverage counts visits and selected arrows. Unvisited routes have no support from this sample.'])
    (out / 'legacy.json').write_text(json.dumps(result, indent=2)+'\n')
    cases.sort(key=lambda row: (list(COHORTS).index(row['cohort']), row['case']))
    (out / 'legacy-cases.csv').write_bytes(table(cases, ['cohort', 'case', 'sha256', *metrics]))
    (out / 'legacy-coverage.csv').write_bytes(table(coverage))
    (out / 'legacy-questions.csv').write_bytes(table(semantics))
    with (out / 'legacy-review.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['case', 'visit', 'question', 'arrow', 'historicalAnswer', 'review', 'relatedVisit'])
        w.writerows(exceptions)
    print(json.dumps(groups['combined']))


SELECTION_FIELDS = ('case', 'sha256', 'visits', 'arrows', 'starts', 'recordContext',
                    'negativeRetainedInRecord', 'needsIndependentMatchReview', 'needsBindings')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--expect', help='Reject bytes differing from the reviewed candidate SHA-256.')
    parser.add_argument('--rebuild', nargs=3, type=Path, metavar=('ROOT', 'SELECTION', 'COVERAGE'))
    args = parser.parse_args()
    source = Graph(HERE.parent / 'v5', V5)
    parent = Graph(HERE.parent / 'v8r1', V81)
    graph = Graph(HERE, args.expect)
    args.output.mkdir(parents=True, exist_ok=True)
    if args.rebuild:
        raw = rebuild(*args.rebuild, source)
        require(digest(raw) == PROJECTION, 'Projection drift')
        (args.output / 'legacy-input.jsonl').write_bytes(raw)
    else:
        raw = pinned(HERE / 'legacy-input.jsonl', PROJECTION)
    audit([json.loads(line) for line in raw.splitlines()], source, parent, graph, args.output)
