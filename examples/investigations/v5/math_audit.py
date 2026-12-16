"""Check the draft.5 graph from the framework root. Uses Python 3.11+ only.

Reach is existential across compatible, supported histories. A directed path
does not establish that its evidence exists, or that a case passed review.
"""
import argparse
import csv
import json
from collections import Counter, defaultdict, deque
from hashlib import sha256
from pathlib import Path

BLIND = Path('examples/investigations/blind')
BASE_PIN = 'f7786cf3c612024599a1716d52095460f942eb30cdceeaa8a794f977efaf9314'
VERSION = '4.0.0-draft.5'
PREFIX = 'urn:orcira:core:'
HANDOFF = 'handoff'
PRIMARY = {f'Q{i}' for i in range(1, 8)}
ANSWERS = ('yes', 'no', 'unknown')
OWN = 'own-bound-assessment-evidence'
MATCH = {'primary-match', 'independent-match', 'restored-event-match'}
VALIDATE = {'primary-validation', 'independent-validation', 'restored-provenance', 'restored-corroboration'}
FIELDS = ('proposition', 'parameters', 'applicabilityCriteria', 'assessmentCriteria', 'evidenceRequirements')


def check(condition, message):
    if not condition:
        raise ValueError(message)


def short(identifier):
    check(identifier.startswith(PREFIX), f'Unexpected public identifier {identifier}')
    return identifier.removeprefix(PREFIX)


def distances(roots, adj):
    depth = dict.fromkeys(roots, 0)
    queue = deque(depth)
    while queue:
        source = queue.popleft()
        for target in adj[source]:
            if target not in depth:
                depth[target] = depth[source] + 1
                queue.append(target)
    return depth


def walk(roots, adj):
    return set(distances(roots, adj))


def index_graph(graph, base):
    """Preserve all ordinary starts, question meanings, guards and route order."""
    check(graph['version'] == VERSION and graph['id'] == base['id'], 'Expected the draft.5 Core definition')
    check(graph['dependencies'] == [], 'Unexpected graph dependencies')
    check(graph['entryQuestionIds'] == [*base['entryQuestionIds'], PREFIX + HANDOFF],
          'Keep the 336 ordinary starts unchanged and append only handoff for case review')
    starts = {short(s) for s in graph['entryQuestionIds']} - {HANDOFF}
    questions = {short(q['id']): q for q in graph['questions']}
    check(len(questions) == len(graph['questions']) == 607, 'Expected 607 distinct questions')
    check(len(starts) == 336 and starts <= questions.keys(), 'Invalid ordinary starts')
    prerequisites = {}
    visit_bound = set()
    for q, old in zip(graph['questions'], base['questions'], strict=True):
        key = short(q['id'])
        meta, before = q['metadata'], old['metadata']
        check(q['id'] == old['id'] and key == meta['displayId'], f'{key}: question identity or order changed')
        check(all(q[k] == old[k] for k in (*FIELDS, 'prompt')), f'{key}: meaning or binding changed')
        check(all(meta[k] == before[k] for k in ('domain', 'archetype', 'source', 'layerId')),
              f'{key}: domain, role, provenance or layer changed')
        required = before.get('resumePrerequisites', [])
        if OWN in required:
            visit_bound.add(key)
            check(meta.get('assessmentEvidence') == 'visit-bound', f'{key}: missing visit-bound evidence rule')
        expected = ['case-inventory'] if key == HANDOFF else [k for k in required if k != OWN]
        check(meta.get('resumePrerequisites', []) == expected, f'{key}: expected prerequisites {expected}')
        prerequisites[key] = tuple(expected)

    adj = {s: set() for s in questions}
    rev = {s: set() for s in questions}
    guards = {s: {a: set() for a in ANSWERS} for s in questions}
    edges = {}
    for e in graph['transitions']:
        key = short(e['id'])
        s, a, t = short(e['sourceQuestionId']), e['guardOutcome'], short(e['targetQuestionId'])
        check(s in adj and a in ANSWERS and t in adj, f'{key}: unknown endpoint or guard')
        check(key == f'{s}-{a}-{t}' and key not in edges, f'{key}: duplicate or mismatched transition')
        edges[key] = (s, a, t)
        adj[s].add(t)
        rev[t].add(s)
        guards[s][a].add(t)
    for s, q in questions.items():
        if q['metadata']['archetype'] == 'terminal':
            check(not adj[s], f'{s}: terminal has outgoing guards')
        else:
            for a in ANSWERS:
                check(guards[s][a], f'{s}: missing {a} guard')
    expected = [short(e['id']) for e in base['transitions']]
    check(list(edges) == expected and len(edges) == 1922,
          f'Guarded transitions changed, missing {sorted(set(expected) - edges.keys())}, '
          f'extra {sorted(edges.keys() - set(expected))}. Preserve route order.')
    check(len(visit_bound) == 230 and len(starts & visit_bound) == 158,
          'Expected 230 visit-bound questions including 158 resume entries')
    check(all(not rev[s] for s in starts & visit_bound), 'First-visit entry has an incoming transition')
    return questions, starts, prerequisites, visit_bound, adj, rev, guards, edges


def access(questions, starts, prerequisites, first, adj, guards):
    # Only resumption checks prior assessments. A selected transition supplies
    # its own origin. The case inventory entry never participates in closure.
    signature, rule = {}, {}
    for s, q in questions.items():
        m = q['metadata']
        signature[s] = (m['domain'], tuple(sorted(q['parameters'])))
        rule[s] = (m['source']['references'] or [{}])[0].get('rule', 'shared')
    fresh = {s for s in starts if not prerequisites[s]}
    resumes = starts - fresh
    check(len(fresh) == 67 and PRIMARY <= fresh, 'Expected 67 fresh starts including the seven primaries')

    def closure(roots, allowed=resumes):
        reached = walk(roots, adj)
        while True:
            proofs = defaultdict(set)
            for s in reached:
                available = proofs[signature[s]]
                available.add('retained-assessment-record')
                if rule[s] in MATCH:
                    available.add('matching-record')
                if rule[s] in VALIDATE:
                    available.add('validated-event')
            add = {s for s in allowed - reached if proofs[signature[s]].issuperset(prerequisites[s])}
            if not add:
                return reached
            reached = walk(reached | add, adj)

    # A constructive two-visit witness avoids relying on mutually enabling
    # resumes. Hold all subject values and the interval fixed within a witness.
    witnesses = {}
    for s in sorted(resumes):
        pairs = [(m, v) for m in PRIMARY for v in guards[m]['yes']
                 if signature[m] == signature[v] == signature[s] and rule[m] in MATCH and rule[v] in VALIDATE]
        check(pairs, f'{s}: no same-domain match and validation witness with the same binding fields')
        witnesses[s] = min(pairs)
    primary = walk(PRIMARY, adj)
    direct = walk(fresh, adj)
    # In draft.4 no first visit of these entries could have an earlier
    # assessment of itself. None had an incoming route to supply that visit.
    previous = closure(fresh, resumes - first)
    strict = closure(fresh)
    check(strict == questions.keys(), f'Unreachable questions {sorted(questions.keys() - strict)}')
    check((len(primary), len(direct), len(previous), len(strict)) == (152, 217, 355, 607),
          'Primary, fresh, previous or strict reach changed')
    check(first <= strict - previous, 'The 158 first visits must all be newly accessible')
    bands = {'Primary': primary, 'Focused': direct - primary, 'Resume': previous - direct,
             'FirstVisit': first, 'Downstream': strict - previous - first}
    return fresh, direct, previous, strict, bands, closure, witnesses


def components(vertices, adj, rev):
    def partition(both_ways):
        rest = set(vertices)
        groups = []
        for s in vertices:
            if s in rest:
                group = walk([s], adj) & walk([s], rev) if both_ways else walk([s], weak)
                groups.append(group)
                rest -= group
        return sorted(groups, key=len, reverse=True)

    weak = {s: adj[s] | rev[s] for s in vertices}
    strong = partition(True)
    weak_sizes = list(map(len, partition(False)))
    cyclic = [b for b in strong if len(b) > 1 or any(s in adj[s] for s in b)]
    check(len(strong) == 526 and list(map(len, cyclic)) == [82, 1] and weak_sizes == [592] + [1] * 15,
          'Unexpected connectivity or cycle decomposition')
    return strong, weak_sizes, cyclic


def game(goals, guards, terminals, arbitrary=False):
    """Least fixed point on one branch. Every answer needs a winning move.
    For arbitrary choice, every move after every answer must be winning.
    Simultaneous rounds give worst-case hop bounds, including zero at goals.
    """
    rank = dict.fromkeys(goals, 0)
    while True:
        added = {}
        for s in guards.keys() - rank.keys() - terminals:
            groups = guards[s].values()
            if arbitrary:
                if all(group <= rank.keys() for group in groups):
                    added[s] = 1 + max(rank[t] for group in groups for t in group)
            elif all(group & rank.keys() for group in groups):
                added[s] = 1 + max(min(rank[t] for t in group if t in rank) for group in groups)
        if not added:
            return rank
        rank.update(added)


def removals(modes, edges, adj, ordered):
    """Structural reach only. Exclude the removed question from secondary loss."""
    baseline = {k: walk(roots, adj) for k, roots in modes.items()}
    outgoing = {s: [] for s in adj}
    for key, (s, _, t) in edges.items():
        outgoing[s].append((key, t))

    def cut(skip=None, drop=None, pair=None):
        losses = {}
        for k, roots in modes.items():
            seen = roots - {skip}
            queue = list(seen)
            for s in queue:
                for key, t in outgoing[s]:
                    if t != skip and t not in seen and key != drop and pair != (s, t):
                        seen.add(t)
                        queue.append(t)
            losses[k] = ordered(baseline[k] - seen - {skip})
        return losses

    nodes = {s: cut(skip=s) for s in adj}
    transitions = {key: cut(drop=key) for key in edges}
    pairs = {(s, t): cut(pair=(s, t)) for s in adj for t in sorted(adj[s])}

    def stats(test):
        result = {}
        for mode in modes:
            worst = max(len(loss[mode]) for loss in test.values())
            result[mode] = dict(nonzero=sum(bool(loss[mode]) for loss in test.values()), max=worst,
                                leaders={key if isinstance(key, str) else '-'.join(key): loss[mode]
                                         for key, loss in test.items() if len(loss[mode]) == worst})
        return result

    summary = dict(nodes=stats(nodes), guards=stats(transitions), pairs=stats(pairs))
    for kind, expected in [('nodes', [(56, 23), (63, 13), (148, 9)]),
                           ('guards', [(65, 4), (64, 4), (119, 6)]),
                           ('pairs', [(83, 4), (82, 4), (165, 6)])]:
        check([(v['nonzero'], v['max']) for v in summary[kind].values()] == expected,
              f'Changed {kind} removal effects')
    return nodes, transitions, pairs, summary


def cross_domain(modes, adj, domain, edges):
    result = {}
    for mode in ('intact', 'removePivots', 'localOnly'):
        def keep(s, t):
            return mode == 'intact' or domain[s] == domain[t] or (mode == 'removePivots' and t not in PRIMARY)

        matrix = {s: {t for t in adj[s] if keep(s, t)} for s in adj}
        result[mode] = dict(pairsRemoved=sum(len(adj[s] - matrix[s]) for s in adj),
                            guardsRemoved=sum(not keep(s, t) for s, _, t in edges.values()),
                            each={s: len(walk([s], matrix)) for s in sorted(PRIMARY)},
                            union={k: len(walk(roots, matrix)) for k, roots in modes.items()})
    return result


def observed(folder, graph, pin, edges, direct):
    """Count the twenty original scenarios exactly once, preserving record pins."""
    files = sorted(folder.glob('*.record.json'))
    check([p.name for p in files] == [f'{i:02}.record.json' for i in range(1, 21)],
          'Expected only 01.record.json through 20.record.json')
    nodes, routes = defaultdict(set), defaultdict(set)
    outcomes, states, pins = Counter(), set(), set()
    selections = 0
    for path in files:
        case = path.name.split('.')[0]
        record = json.loads(path.read_bytes())
        check(record['metadata']['caseId'] == case, f'{case}: wrong case identity')
        ref, = record['definitionReferences']
        pins.add((ref['version'], ref['sha256']))
        check(ref['id'] == graph['id'] and len(pins) == 1 and
              pins <= {('4.0.0-draft.4', BASE_PIN), (VERSION, pin)}, f'{case}: inconsistent record pin')
        entries = record['entries']
        visits = {e['id']: e for e in entries if e['type'] == 'QuestionInstance'}
        assessments = {e['id']: e for e in entries if e['type'] == 'Assessment'}
        for visit in visits.values():
            q = short(visit['questionId'])
            check(q in direct and visit['definitionRef'] == ref, f'{case}: unexpected visit or pin at {q}')
            nodes[q].add(case)
        for e in assessments.values():
            q = short(visits[e['targetInstanceId']]['questionId'])
            states.add((q, e['outcome']))
            outcomes[e['outcome']] += 1
        for e in entries:
            for sel in e.get('selections', []):
                key = short(sel['transitionId'])
                assessment = assessments[e['selectedAssessmentId']]
                source = visits[assessment['targetInstanceId']]
                target = visits[sel['targetInstanceId']]
                triple = (short(source['questionId']), assessment['outcome'], short(target['questionId']))
                check(edges.get(key) == triple and e['targetInstanceId'] == source['id'] and
                      target['origin']['originDecisionId'] == e['id'], f'{case}: mismatched selected guard {key}')
                routes[key].add(case)
                selections += 1
    version, digest = pins.pop()
    stats = dict(histories=len(files), recordVersion=version, recordSha256=digest,
                 nodes=len(nodes), guards=len(routes), states=len(states), outcomes=outcomes, selections=selections,
                 shared=sum(len(x) > 1 for x in nodes.values()), sharedGuards=sum(len(x) > 1 for x in routes.values()))
    check((len(nodes), len(routes), len(states), selections, stats['shared'], stats['sharedGuards']) ==
          (119, 204, 148, 292, 72, 43) and outcomes == dict(yes=192, no=31, unknown=89),
          f'Original twenty coverage changed {stats}')
    return nodes, routes, states, stats


def guard_example(edges):
    """Trace selected parent links only. Reader claims are separate from the twenty."""
    claims = defaultdict(list)
    for reader in ('maple', 'pine'):
        cases = json.loads((BLIND / 'trial' / f'{reader}.json').read_bytes())
        for case in cases:
            steps = case['steps']
            for number, claim in enumerate(case['claims'], 1):
                i = claim['step']
                check(1 <= i <= len(steps), 'Invalid claim step')
                while i:
                    step = steps[i - 1]
                    check(0 <= step['from'] < i, 'Invalid reader parent')
                    i = step['from']
                    if i:
                        parent = steps[i - 1]
                        key = '-'.join((parent['q'], parent['answer'], step['q']))
                        check(key in edges, f'{reader} {case["id"]}{number}: lost selected guard {key}')
                        claims[key].append(f'{reader} {case["id"]}{number}')
    expected = {'commit-no-history': ['maple L1', 'maple L2', 'maple L4', 'maple L5', 'pine L1', 'pine L2', 'pine L4'],
                'received-unknown-inventory': ['maple C5']}
    example = {key: claims[key] for key in expected}
    check(example == expected, f'Case C/L selected claim paths changed {example}')
    before = {(s, t) for s, _, t in edges.values()}
    after = {(s, t) for key, (s, _, t) in edges.items() if key not in example}
    check(after == before, 'Guard deletion unexpectedly changed unlabelled adjacency')
    return claims, example


def audit(graph_file, folder, dest):
    baseline = (BLIND / 'shared/core.definition.json').read_bytes()
    check(sha256(baseline).hexdigest() == BASE_PIN, 'Unexpected draft.4 baseline')
    raw = graph_file.read_bytes()
    graph, pin = json.loads(raw), sha256(raw).hexdigest()
    q, starts, pre, bound, adj, rev, guards, edges = index_graph(graph, json.loads(baseline))
    first = starts & bound
    fresh, direct, previous, strict, bands, closure, witnesses = access(q, starts, pre, first, adj, guards)
    primary = bands['Primary']
    modes = dict(primary=PRIMARY, fresh=fresh, declared=starts)
    terminals = {s for s in q if not adj[s]}
    domain = {s: item['metadata']['domain'] for s, item in q.items()}
    band = {s: label for label, members in bands.items() for s in members}
    index = {s: i for i, s in enumerate(q)}

    def ordered(items):
        return sorted(items, key=index.get)

    use_q, use_e, use_a, usage = observed(folder, graph, pin, edges, direct)
    claims, example = guard_example(edges)
    strong, weak, cyclic = components(q, adj, rev)
    component = {s: n for n, group in enumerate(strong, 1) for s in group}
    possible = distances([HANDOFF], rev)
    strategy = game([HANDOFF], guards, terminals)
    forced = game([HANDOFF], guards, terminals, arbitrary=True)
    stop = game(terminals, guards, terminals)
    inevitable = game(terminals, guards, terminals, arbitrary=True)
    check(forced.keys() <= strategy.keys() <= possible.keys() and stop.keys() == q.keys(),
          'Invalid branch fixed points')
    check(tuple(map(len, (possible, strategy, forced, stop, inevitable))) == (400, 48, 28, 607, 246),
          'Branch handoff or stopping guarantee changed')
    check(len(terminals) == 92 and HANDOFF in terminals and len(rev[HANDOFF]) == 42,
          'Terminal or handoff topology changed')
    loss, edge_loss, pair_loss, cuts = removals(modes, edges, adj, ordered)

    def stats(members):
        return dict(nodes=len(members), routes=sum(s in members for s, _, _ in edges.values()),
                    terminals=len(members & terminals), possible=len(members & possible.keys()),
                    strategy=len(members & strategy.keys()), forced=len(members & forced.keys()),
                    alwaysStops=len(members & inevitable.keys()))

    groups = defaultdict(list)
    for s, item in q.items():
        groups[json.dumps([item[k] for k in FIELDS], sort_keys=True)].append(s)
    same = {s: [t for t in group if t != s] for group in groups.values() for s in group}
    meaning = dict(prompt=len({item['prompt'] for item in q.values()}), five=len(groups),
                   repeated=sum(len(g) > 1 for g in groups.values()),
                   pairs=sum(len(g) * (len(g) - 1) // 2 for g in groups.values()))
    check(meaning == dict(prompt=239, five=482, repeated=30, pairs=509), 'Question group counts changed')

    # A strategy selects one available target after seeing the answer. A case
    # can separately request inventory review, even at a different branch sink.
    answer_rows = []
    for s in q:
        for a, targets in guards[s].items():
            paths = targets & possible.keys()
            kind = ('terminal' if s in terminals else 'already cut off' if s not in possible else
                    'loses handoff' if not paths else 'mixed' if paths != targets else 'keeps a path')
            answer_rows.append(dict(id=s, answer=a, tier=band[s], options=len(targets),
                                    next=' '.join(ordered(targets)), classification=kind,
                                    withPath=' '.join(ordered(paths)), robust=' '.join(ordered(targets & strategy.keys())),
                                    seen=(s, a) in use_a))
    counts = Counter(r['classification'] for r in answer_rows)
    check(counts == {'keeps a path': 443, 'mixed': 64, 'loses handoff': 690, 'already cut off': 348,
                     'terminal': 276}, f'Guard behavior changed {counts}')
    answers = dict(classification=counts, completeNonterminalGroups=sum(bool(r['options']) for r in answer_rows),
                   choices=sum(r['options'] > 1 for r in answer_rows), maximum=max(r['options'] for r in answer_rows),
                   lossesByAnswer=Counter(r['answer'] for r in answer_rows if r['classification'] == 'loses handoff'),
                   freshSourcesWithStrategy=ordered(fresh & strategy.keys()),
                   primaryLosses=sum(r['classification'] == 'loses handoff' and r['id'] in primary for r in answer_rows))
    root_rows = [dict(id=s, title=q[s]['metadata']['title'], domain=domain[s], viaTransitions=len(walk([s], adj)),
                      scopedUpper=len(closure({s})), canHandoff=s in possible, strategy=s in strategy, forced=s in forced)
                 for s in ordered(fresh)]
    totals = dict(primary=primary, fresh=direct, prior=previous, strict=strict, definition=set(q),
                  blocked=q.keys() - strict, starts=fresh, newlyReachable=strict - previous)
    summary = dict(sha256=pin, version=VERSION, priorSha256=BASE_PIN,
                   reachModel='Union across compatible supported histories. Resumes require prior scoped assessments.',
                   bands={k: stats(v) for k, v in bands.items()}, totals={k: stats(v) for k, v in totals.items()},
                   entries=len(starts), fresh=len(fresh), resumes=len(starts - fresh), visitBound=len(bound),
                   firstVisits=len(first), activatedResumeEntries=len(starts - direct),
                   resumedRequirements=Counter(' + '.join(pre[s]) for s in ordered(starts - fresh)),
                   caseReview=dict(question=HANDOFF, prerequisite=pre[HANDOFF], countedAsStart=False,
                                   scope='Separate case inventory review. The graph does not prove a successful handoff.'),
                   branchModel='Includes handoff at distance zero. Strategy chooses after the answer. Forced allows any choice.',
                   handoffIn=sum(t == HANDOFF for _, _, t in edges.values()), predecessorsH=len(rev[HANDOFF]),
                   maxStop=max(stop.values()), maxHandoff=max(strategy.values()), pairs=len(pair_loss),
                   zeroIn=sum(not rev[s] for s in q), isolates=[s for s in q if not adj[s] and not rev[s]],
                   weak=weak, components=len(strong), cyclic=list(map(ordered, cyclic)),
                   largestSingleFresh=max(r['viaTransitions'] for r in root_rows),
                   singleRootMaxScopedUpper=max(r['scopedUpper'] for r in root_rows),
                   cutModel='Structural loss from primaries, fresh or all ordinary entries. No review entry or proof checks.',
                   cuts=cuts, cross=cross_domain(modes, adj, domain, edges),
                   domain={d: Counter(band[s] for s in q if domain[s] == d) for d in sorted(set(domain.values()))},
                   domainPairs={k: len({(domain[s], domain[t]) for s, _, t in edges.values()
                                        if s in nodes and domain[s] != domain[t]})
                                for k, nodes in [('fresh', direct), ('prior', previous), ('strict', strict)]},
                   marginalAccess={s: ordered(walk([s], adj) - previous) for s in ordered(first)},
                   answerGroups=answers, observed={'original-twenty': usage}, guardExample=example, meaning=meaning)
    check(summary['totals']['newlyReachable']['routes'] == 704 and len(pair_loss) == 1587 and
          summary['largestSingleFresh'] == 156 and answers['completeNonterminalGroups'] == 1545,
          'Graph coverage changed')

    def losses(row):
        return {k + 'Loss': ' '.join(v) for k, v in row.items()}

    pq, fq = distances(PRIMARY, adj), distances(fresh, adj)
    node_rows = []
    for s, item in q.items():
        m = item['metadata']
        entry = ('Case review' if s == HANDOFF else 'Fresh' if s in fresh else
                 'Resume' if s in starts else 'Transition')
        handoff = ('handoff' if s == HANDOFF else 'forced' if s in forced else 'strategy' if s in strategy
                   else 'possible' if s in possible else 'no path')
        node_rows.append(dict(id=s, title=m['title'], domain=domain[s], tier=band[s], entry=entry,
                              rule=(m['source']['references'] or [{}])[0].get('rule', 'shared'),
                              archetype=m['archetype'], prerequisites=' '.join(pre[s]),
                              assessmentEvidence=m.get('assessmentEvidence', ''), witness=' '.join(witnesses.get(s, ())),
                              predecessors=len(rev[s]), targets=len(adj[s]), routes=sum(map(len, guards[s].values())),
                              component=component[s], componentSize=len(strong[component[s] - 1]),
                              distancePrimary=pq.get(s, ''), distanceFresh=fq.get(s, ''),
                              distanceToHandoff=possible.get(s, ''), handoff=handoff, robustHops=strategy.get(s, ''),
                              stopHops=stop[s], forcedStop=inevitable.get(s, ''), **losses(loss[s]),
                              cases20=' '.join(sorted(use_q.get(s, ()))), sameFive=' '.join(same[s]),
                              prompt=item['prompt'], fields=' '.join(item['parameters']), **item['assessmentCriteria']))
    edge_rows = []
    for key, (s, a, t) in edges.items():
        edge_rows.append(dict(id=key, source=s, answer=a, target=t, sourceDomain=domain[s], targetDomain=domain[t],
                              tier=band[s], reachable=s in strict, choices=len(guards[s][a]),
                              canContinueToHandoff=t in possible, **losses(edge_loss[key]),
                              cases20=' '.join(sorted(use_e.get(key, ()))),
                              confirmationClaims=' | '.join(claims.get(key, ()))))
    pair_rows = [dict(source=s, target=t, guards=' '.join(a for a in ANSWERS if t in guards[s][a]), **losses(row))
                 for (s, t), row in pair_loss.items()]
    dest.mkdir(parents=True, exist_ok=True)
    for name, rows in [('questions', node_rows), ('transitions', edge_rows), ('answer-groups', answer_rows),
                       ('ordered-pairs', pair_rows), ('fresh-starts', root_rows)]:
        with (dest / f'{name}.csv').open('w', encoding='utf-8', newline='') as out:
            writer = csv.DictWriter(out, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
    (dest / 'summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('graph', type=Path)
    parser.add_argument('records', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.graph, args.records, args.output)
    except (KeyError, TypeError, ValueError, OSError) as exc:
        raise SystemExit(f'Math audit failed: {exc}') from exc
    print(json.dumps({k: result[k] for k in ('version', 'totals', 'firstVisits', 'caseReview', 'observed', 'guardExample')}))
