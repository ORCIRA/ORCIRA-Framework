"""Descriptive measures. No credit for implied dependencies or inferred edges."""
import csv
import json
from pathlib import Path
import sys

from engine import D, PIN, Q, E, FRESH, RESUME, check
from leads import audit
from followup import route_card, challenge
from validation import STAGES, readings

TITLES = {'P1':'Mail attachment', 'P2':'Signage edit', 'P3':'Lodging report',
          'P4':'Feed recovery', 'P5':'Cloud read'}


def trail(steps, via):
    """Only cited findings convey proof. Parent and replacement pointers carry history."""
    used = set()
    todo = list(via)
    while todo:
        i = todo.pop()
        if i not in used:
            used.add(i)
            todo.extend(steps[i-1]['uses'])
    return used


def assess(steps, answer, gold):
    path = trail(steps, answer['via'])
    refs = {k for i in path for k in steps[i-1]['refs']}
    superseded = {s['replaces'] for s in steps if s['replaces']}
    return dict(trail=sorted(path), refs=sorted(refs), missing=sorted(set(gold[1:])-refs),
                stale=sorted(superseded & path), expected=gold[0][0], correct=answer['a']==gold[0][0])


def link(before, current):
    return E.get((before['q'], before['a'], current['q']))


def inspect_route(steps, s):
    prior = steps[:s['id']-1]
    superseded = {v['replaces'] for v in prior}
    options = [p['id'] for p in prior if link(p, s) and not (trail(prior, [p['id']]) & superseded)]
    edge = link(prior[s['parent']-1], s) if s['parent'] else None
    if s['replaces']:
        route = 'revisit'
    elif s['q']=='GAP':
        route = 'gap'
    elif s['parent']:
        route = 'linked' if edge else 'unlisted'
    else:
        route = 'start' if s['q'] in FRESH else 'restricted'
    entry = ('none' if s['q']=='GAP' else 'open' if s['q'] in FRESH else
             'resume' if s['q'] in RESUME else 'linked only')
    return dict(route=route, entry=entry, potential=options,
                rule=edge['metadata']['leadBasis'] if edge else '',
                live_parent=bool(s['parent'] and s['parent'] in options))


def reuse(steps, reports, source, target):
    earlier = set(reports[source-1]['via'])
    later = set(reports[target-1]['via'])
    direct = {i for j in later for i in steps[j-1]['uses']}
    if direct & earlier:
        return 'direct'
    if (trail(steps, later)-later) & earlier:
        return 'transitive'
    if later & earlier:
        return 'shared'
    return 'separate'


def analyze(lane, reader, desk, review):
    c, rows, key = desk.case, desk.steps, desk.case['key']
    info = dict(case=c['id'], arm=desk.arm, lane=lane, reader=reader)
    flags = {x['id']:x['why'] for x in review['invalidSteps']}
    steps = [dict(**s, **inspect_route(rows, s), flag=flags.get(s['id'],''),
                  prompt=Q[s['q']]['prompt'] if s['q'] in Q else 'No selected Core question')
             for s in rows]
    run = dict(**info, title=TITLES[c['id']], alert=c['alert'], update=c['update'], trap=key['trap'],
               exhibits=desk.exhibits, claims=c['claims'], steps=steps, issues=review['issues'])
    claims, pairs = [], []
    required = {k for stage in STAGES for item in key[stage] for k in item[1:]}
    for phase in STAGES:
        visible = [s for s in steps if s['stage']=='before' or phase=='after']
        answers = desk.answers[phase]
        run[phase] = []
        for j, answer in enumerate(answers,1):
            gold = key[phase][j-1]
            audit = review[phase][j-1]
            measure = assess(visible, answer, gold)
            proof = [steps[i-1] for i in measure['trail']]
            changed = j in key['changes']
            old = set(desk.answers['before'][j-1]['via'])
            matches = audit['a']==answer['a']
            result = dict(**answer, **measure, changed=changed, agreement=matches,
                          direct=matches and audit['grade']=='direct',
                          new_visit=any(s['stage']=='after' for s in proof),
                          correction=any(s['stage']=='after' and 'U' in s['refs'] for s in proof),
                          reassessed=any(s['id'] in answer['via'] and s['replaces'] in old
                                         and s['stage']=='after' for s in proof),
                          gaps=[s['id'] for s in proof if s['q']=='GAP'],
                          flags=[s['id'] for s in proof if s['flag']])
            result['cited'] = result['correct'] and not result['missing'] and not result['stale']
            result['screened'] = result['cited'] and result['direct'] and not (result['gaps'] or result['flags'])
            run[phase].append(dict(**result, review=audit))
            claims.append(dict(**info, phase=phase, number=j, claim=c['claims'][j-1],
                               **result, required=gold[1:], recovered=audit['a'], grade=audit['grade'],
                               reconstruction=audit['via'], note=audit['note']))
        for x, y in key['reuse']:
            pairs.append(dict(**info, phase=phase, prerequisite=x, dependent=y,
                              prerequisite_visits=answers[x-1]['via'], dependent_visits=answers[y-1]['via'],
                              reuse=reuse(visible, answers, x, y)))
    changes = [r for r in claims if r['phase']=='after' and r['changed']]
    stable = [r for r in claims if r['phase']=='after' and not r['changed']]
    starts = [s for s in steps if not s['parent'] and not s['replaces']]
    counts = dict(
        visits=len(steps), before=sum(s['stage']=='before' for s in steps),
        after=sum(s['stage']=='after' for s in steps),
        requests=sum(s['source']!='-' for s in steps),
        outside_key=sum(s['source']!='-' and s['source'] not in required for s in steps),
        starts=len(starts), starts_with_prior_option=sum(bool(s['potential']) for s in starts),
        restricted=sum(s['route']=='restricted' for s in steps),
        leads=sum(bool(s['parent']) for s in steps), listed=sum(s['route']=='linked' for s in steps),
        live=sum(s['live_parent'] for s in steps),
        revisits=sum(bool(s['replaces']) for s in steps),
        gap_starts=sum(s['q']=='GAP' and not s['replaces'] for s in steps),
        gaps=sum(s['q']=='GAP' for s in steps), flags=len(flags),
        verdicts=len(claims), preliminary=sum(a['correct'] for a in run['before']),
        final=sum(a['correct'] for a in run['after']), cited=sum(a['cited'] for a in claims),
        agreement=sum(a['agreement'] for a in claims), direct=sum(a['direct'] for a in claims),
        screened=sum(a['screened'] for a in claims), stale=sum(bool(a['stale']) for a in claims),
        changed=len(changes), recovered=sum(a['correct'] and run['before'][a['number']-1]['correct'] for a in changes),
        with_correction=sum(a['correction'] for a in changes), reassessed=sum(a['reassessed'] for a in changes),
        stable=len(stable), drift=sum(a['a']!=run['before'][a['number']-1]['a'] for a in stable),
        stable_via=sum(a['via']==run['before'][a['number']-1]['via'] for a in stable),
        pairs=len(pairs), reused=sum(p['reuse'] in ('direct','transitive') for p in pairs))
    return run, dict(**info, **counts), claims, pairs, [dict(**info, **s) for s in steps]


def csv_file(path, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k: ' '.join(map(str, v)) if isinstance(v, list) else v for k,v in row.items()})


def write(out):
    out.mkdir(parents=True, exist_ok=True)
    results = sorted((analyze(*data) for data in readings()), key=lambda r: (r[0]['case'], r[0]['arm']!='graph'))
    runs = [r[0] for r in results]
    cases = [r[1] for r in results]
    claims, pairs, steps = [[s for r in results for s in r[i]] for i in (2,3,4)]
    for name, rows in [('cases', cases), ('steps', steps), ('claims', claims),
                       ('dependencies', pairs), ('gaps', [s for s in steps if s['q']=='GAP' or s['flag']])]:
        csv_file(out/(name+'.csv'), rows)
    leads = audit(steps)
    csv_file(out/'leads.csv', leads)
    index = {(x['lane'],x['visit']):x for x in leads}
    for run in runs:
        for s in run['steps']:
            n = index.get((run['lane'],s['id']))
            if n:
                s['scopeReview'] = n['review']
                s['scopeNote'] = n['comment']
                s['retained'] = n['retained']
    cards = [route_card(*key) for key in E]
    csv_file(out/'proposed-guidance.csv', cards)
    affected = challenge(runs)
    csv_file(out/'withdrawals.csv', affected)
    for run, finding in zip(runs,affected):
        run['withdrawal'] = finding
    totals = {}
    for arm in ('graph','catalog'):
        observations = [r for r in cases if r['arm']==arm]
        counts = {k:sum(r[k] for r in observations) for k,v in cases[0].items() if type(v) is int}
        counts['leads_requesting_source'] = sum(bool(s['parent']) and s['source']!='-' for s in steps if s['arm']==arm)
        counts['listed_requesting_source'] = sum(s['route']=='linked' and s['source']!='-' for s in steps if s['arm']==arm)
        totals[arm] = counts
    summary = dict(core=PIN, questions=len(Q), transitions=len(E), trials=len(runs),
                   post_trial=dict(defined_cards=len(cards), named_retention=sum(bool(c['retained']) for c in cards),
                                   withdrawal_runs=len(affected),
                                   evidence_exact=sum(r['evidence_exact'] for r in affected),
                                   navigation_exact=sum(r['navigation_exact'] for r in affected)),
                   lead_review={g:sum(r['review']==g for r in leads)
                                for g in ('consistent','changed scope','uncertain')}, **totals)
    bundle = dict(summary=summary, runs=runs)
    for name,obj in [('summary', summary), ('study',bundle)]:
        (out/(name+'.json')).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
    template = (D/'viewer.html').read_text()
    check(template.count('__STUDY_JSON__')==1, 'Template marker')
    encoded = json.dumps(bundle,ensure_ascii=True,separators=(',',':')).replace('<',r'\u003c')
    (out/'ORCIRA-Progressive.html').write_text(template.replace('__STUDY_JSON__', encoded))
    return summary


if __name__ == '__main__':
    print(json.dumps(write(Path(sys.argv[1])),indent=2))
