"""Build synthetic case records from reviewed judgments, never from frequency labels."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
GRAPH = HERE.parent/'shared/core.definition.json'
RANKING = HERE/'ranking.json'
FIXTURES = HERE/'cases.json'
HANDOFF = 'handoff'
SCOPE = '2026-01-12 08:00–10:00 UTC'
LIMITS = {
    'Physical custody': {'error/Loss','misuse/Possession abuse'},
    'Physical disposal': {'error/Disposal error'},
    'Inducement': {'social/Bribery'},
    'Use of remembered information': {'misuse/Knowledge abuse'},
}


def read(path):
    return json.loads(path.read_bytes())


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n')


def census(data):
    rows = data['ranking']
    assert len(rows) == data['patterns'] == 366
    assert [t['rank'] for t in rows] == list(range(1,367))
    assert len({tuple(t['actions']) for t in rows}) == len(rows)
    assert sorted(rows,key=lambda r:(-r['count'],r['actions'])) == rows
    assert all(t['count'] == sum(t['years'].values()) and t['count'] > 0 for t in rows)
    years = Counter()
    for t in rows:
        years.update(t['years'])
    assert dict(years) == data['byYear'] and years.total() == data['eligible'] == 5664
    assert sum(t['count'] for t in rows[:100]) == data['top100'] == 5353
    assert rows[99]['count'] == data['cutoff'] == 3
    assert sum(t['count']==3 for t in rows) == data['tiesAtCutoff'] == 20
    assert sum(t['count']>3 for t in rows) == data['aboveCutoff'] == 83
    # Sensitivity only. Hold the original ranking fixed for the replay.
    recent = {t['rank']:sum(n for y,n in t['years'].items() if int(y)>=2024) for t in rows}
    recent_order = sorted((t for t in rows if recent[t['rank']]),key=lambda t:(-recent[t['rank']],t['actions']))
    return dict(eligible=data['eligible'],patterns=len(rows),reportsInTop100=data['top100'],
                recentReports=sum(recent.values()),recentPatterns=len(recent_order),
                recentInOriginal100=sum(recent[i] for i in range(1,101)),
                currentWindowOverlap=sum(t['rank']<=100 for t in recent_order[:100]),
                recentLeader=recent_order[0]['rank'],recentLeaderCount=recent[recent_order[0]['rank']])


def trace(case, questions):
    rank = case['rank']
    ident = f'level-{rank:03d}'
    assert all(case[k].strip() for k in ('title','question','gap'))
    assert 3 <= len(case['steps']) <= 9
    steps = []
    for i,(q,parent,answer,observation,*args) in enumerate(case['steps']):
        assert (parent==0 if i==0 else 1<=parent<=i) and q!=HANDOFF
        assert answer in ('yes','no','unknown') and observation.strip()
        fields = [k for k in questions[q]['parameters'] if k not in ('subject','window')]
        assert all(isinstance(v,str) and v.strip() for v in args)
        bindings = dict(zip(fields,args,strict=True))
        primary = next((k for k in ('messageId','fileId','processId','communicationId','principalId',
                       'resourceId','requestId','objectId') if k in fields),None)
        bindings['subject'] = bindings[primary] if primary else (args[0] if args else case['title'])
        steps.append(dict(q=q,answer=answer,from_=parent,evidence=observation,bindings=bindings,
                          inputs=[parent] if parent else []))
    conclusion = case['question']+' '+steps[-1]['answer'].capitalize()+'. '+case['gap']
    steps.append(dict(q=HANDOFF,answer='yes',from_=0,bindings={'subject':ident},
                      evidence=f'The case index preserves all {len(steps)} assessments and their evidence references. '
                      'There are no revisions. Open limits follow. '+case['gap'],inputs=list(range(1,len(steps)+1))))
    for s in steps:
        s['from'] = s.pop('from_')
    return dict(id=ident,title=case['title'],scope=case['title']+'. '+SCOPE,trigger=case['question'],
                conclusion=conclusion,gaps=[dict(after=len(steps),need=case['question'],why=case['gap'])],steps=steps)


def usage(folder):
    questions, edges, states, contexts = (defaultdict(set) for _ in range(4))
    answers = Counter()
    parallel = 0
    for file in sorted(folder.glob('*.record.json')):
        record = read(file)
        cid = record['metadata']['caseId']
        seen = {}
        for e in record['entries']:
            if e['type']=='QuestionInstance':
                q = e['questionId'].split(':')[-1]
                questions[q].add(cid)
                seen[e['id']] = q
            if e['type']=='Assessment':
                q = seen[e['targetInstanceId']]
                states[q+'/'+e['outcome']].add(cid)
                answers[e['outcome']] += 1
            if e['type']=='Decision':
                selections = e.get('selections',[])
                parallel += len(selections)>1
                for s in selections:
                    key = s['transitionId'].split(':')[-1]
                    edges[key].add(cid)
                    contexts[key].add(e['id'])
    return dict(questions=questions, transitions=edges, outcomes=states), dict(
        assessments=answers.total(),answers=answers,selections=sum(map(len,contexts.values())),parallel=parallel)


def replay(out, original):
    records = out/'records'
    records.mkdir(parents=True,exist_ok=True)
    pin = sha256(GRAPH.read_bytes()).hexdigest()
    data = read(RANKING)
    ranking = census(data)
    rows = read(FIXTURES)
    assert [r['rank'] for r in rows] == list(range(1,101))
    assert len({r['question'] for r in rows}) == len({r['title'] for r in rows}) == 100
    qs = {q['metadata']['displayId']:q for q in read(GRAPH)['questions']}
    traces = [trace(r,qs) for r in rows]
    write(out/'traces.json',traces)
    exchange = json.loads(subprocess.check_output(['node',ROOT/'review/core-investigations/exchange.mjs',
        ROOT,records,GRAPH,out/'traces.json','--traces']))
    assert exchange['validated']==100 and exchange['pin']['sha256']==pin
    checks = json.loads(subprocess.check_output(['node',HERE.parent/'validate.mjs',GRAPH,records,'level2']))
    assert checks['sha256']==pin
    write(out/'checks.json',checks)
    before,_ = usage(original)
    now,stats = usage(records)
    counts,overlap = {},{}
    for k,d in now.items():
        first,second = set(before[k]),set(d)
        counts[k] = dict(original=len(first),level2=len(second),both=len(first&second),
                         additional=len(second-first),combined=len(first|second),
                         reusedInLevel2=sum(len(c)>1 for c in d.values()))
        overlap[k] = {key:[sorted(before[k].get(key,())),sorted(d.get(key,()))] for key in sorted(first|second)}
    write(out/'overlap.json',overlap)
    decisions = Counter()
    gaps = defaultdict(list)
    signatures, routes = set(), set()
    table = []
    for row,pattern,review in zip(rows,data['ranking'][:100],checks['results'],strict=True):
        rank = row['rank']
        record = read(records/f'level-{rank:03d}.record.json')
        steps = row['steps']
        signatures.add(tuple((q,p,a) for q,p,a,*rest in steps))
        # Compare ordered guarded selections in decision order. Terminal
        # answers without an outgoing selection cannot create a new route.
        routes.add(tuple(s['transitionId'] for e in record['entries'] for s in e.get('selections',[])))
        findings = [e['outcome'] for e in record['entries'] if e['type']=='Assessment']
        assert findings[-1]=='yes' and findings[-2]==steps[-1][2]
        decisions[findings[-2]] += 1
        limits = [k for k,terms in LIMITS.items() if terms.intersection(pattern['actions'])]
        assert bool(limits)==('Core gap:' in row['gap'])
        for k in limits:
            gaps[k].append(rank)
        table.append(dict(rank=rank,reports=pattern['count'],actions=' | '.join(pattern['actions']),
            case=row['title'],question=row['question'],answer=findings[-2],unknownFindings=review['open'],
            caseReview=review['inventory'],additionalScope=' | '.join(limits),limitations=row['gap'],
            path=' | '.join(f'{n} {q} {a} from {p}' for n,(q,p,a,*extra) in enumerate(steps,1))))
    with (out/'top-100.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=table[0])
        w.writeheader()
        w.writerows(table)
    summary = dict(sha256=pin,ranking=ranking,replays=len(table),decisions=decisions,
        casesWithUnknown=sum(bool(r['open']) for r in checks['results']),distinctRoutes=len(routes),
        distinctAnswerHistories=len(signatures),
        casesWithAdditionalScope=sum(bool(t['additionalScope']) for t in table),limits=gaps,
        coverage=counts,**stats)
    write(out/'summary.json',summary)
    return summary
