"""Audit short investigator maps separately from full, bound replay records."""
from collections import Counter
from pathlib import Path
import csv,hashlib,json,sys

home=Path(__file__).resolve().parent
inputs=home/'inputs'
def read(path): return json.loads(path.read_bytes())
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def short(k): return k.rsplit(':',1)[-1]
def write(path,data): path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def table(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

for line in (inputs/'frozen.sha256').read_text().splitlines():
    hash_,name=line.split()
    assert digest(inputs/name)==hash_,name
g=read(home.parent/'shared/core.definition.json')
questions={short(q['id']):q for q in g['questions']}
entries=set(map(short,g['entryQuestionIds']))
edges={(short(e['sourceQuestionId']),e['guardOutcome'],short(e['targetQuestionId'])):e for e in g['transitions']}
assert len(edges)==len(g['transitions'])==804
roles={'matching-record':{'primary-match','independent-match','restored-event-match'},
       'validated-event':{'primary-validation','independent-validation','restored-provenance','restored-corroboration'}}
def meta(k):return questions.get(k,{}).get('metadata',{})
def rule(k):return (meta(k).get('source',{}).get('references') or [{}])[0].get('rule',k)
def earlier(d,n):return type(d) is int and 1<=d<n
def audit(steps,n,ids):
    s=steps[n-1]
    q=s['q']
    p=s['from']
    marks=[]
    if q not in questions:marks.append('Unknown question')
    if s['a'] not in ('yes','no','unknown'):marks.append('Unrecognized answer')
    if not s['refs'] or set(s['refs'])-ids:marks.append('Missing or invalid exhibit')
    if any(not earlier(d,n) for d in s['deps']):marks.append('Invalid dependency')
    deps=[steps[d-1]['q'] for d in s['deps'] if earlier(d,n) and steps[d-1]['a']=='yes']
    if p==0:
        if q not in entries:marks.append('Unavailable entry')
        for requirement in meta(q).get('resumePrerequisites',[]):
            if not any(rule(d) in roles[requirement] and meta(d)['domain']==meta(q)['domain'] for d in deps):
                marks.append('Missing declared proof for '+requirement)
        return marks,None
    if not earlier(p,n):return marks+['Invalid parent'],None
    parent=steps[p-1]
    edge=edges.get((parent['q'],parent['a'],q))
    if not edge:return marks+['No arrow for this answer'],None
    required=edge['metadata'].get('requiresIndependentMatch')
    if required and short(required) not in deps:marks.append('Missing independent match '+short(required))
    return marks,edge

def compare(folder):
    evidence=read(inputs/'evidence.json')
    ids={c['id']:{e['id'] for e in c['exhibits']} for c in evidence}
    files={p:folder/'blind'/(p+'.json') for p in 'ABCD'}
    runs={p:read(f) for p,f in files.items()}
    index={p:{c['id']:c for c in run} for p,run in runs.items()}
    assert all(len(runs[p])==10 and set(index[p])==set(ids) for p in files)
    flags={cid:{p:{} for p in runs} for cid in ids}
    review=folder/'review'
    review.mkdir(exist_ok=True)
    (review/'submissions.sha256').write_text(''.join(digest(f)+'  ../blind/'+f.name+'\n' for f in files.values()))
    visits=[];reports=[];rows=[];packets=[]
    for cid in ids:
        starts=set();paths=set();sets=[]
        for p in runs:
            case=index[p][cid]
            steps=case['steps']
            assert steps
            children=Counter(s['from'] for s in steps)
            starts.add(steps[0]['q'])
            paths.add(tuple((s['q'],s['a'],s['from']) for s in steps))
            sets.append(set(s['q'] for s in steps))
            ancestry={0:set()}
            count=Counter()
            for n,s in enumerate(steps,1):
                marks,edge=audit(steps,n,ids[cid])
                if marks:flags[cid][p][str(n)]=marks
                q=s['q'];par=s['from'];prior=ancestry.get(par,set())
                parent=steps[par-1] if earlier(par,n) else {}
                count['loops']+=q in prior
                count['entries']+=par==0
                count['resumes']+=par==0 and bool(meta(q).get('resumePrerequisites'))
                count['arrows']+=edge is not None
                ancestry[n]=prior|{q}
                visits.append(dict(packet=cid,agent=p,step=n,question=q,answer=s['a'],parent=par,
                   source=parent.get('q',''),guard=parent.get('a',''),edge=short(edge['id']) if edge else '',
                   deps=' '.join(map(str,s['deps'])),exhibits=' '.join(s['refs']),revisit=int(q in prior),
                   flags=' | '.join(marks),claim=s['claim'],reason=s['why']))
            for i,b in enumerate(case['stuck'],1):
                at=b['at'];assert earlier(at,len(steps)+1)
                v=steps[at-1]
                reports.append(dict(packet=cid,agent=p,report=i,step=at,question=v['q'],answer=v['a'],wanted=b['wanted'],reason=b['why']))
            rows.append(dict(packet=cid,agent=p,first=steps[0]['q'],visits=len(steps),entries=count['entries'],
                resumes=count['resumes'],arrows=count['arrows'],forks=sum(k!=0 and v>1 for k,v in children.items()),
                loops=count['loops'],unknown=sum(s['a']=='unknown' for s in steps),flags=len(flags[cid][p]),
                findings=len(case['findings']),badCitations=sum(not f['refs'] or bool(set(f['refs'])-ids[cid]) for f in case['findings']),
                friction=len(case['stuck'])))
        packets.append(dict(packet=cid,firstQuestions=' '.join(index[p][cid]['steps'][0]['q'] for p in runs),
            distinctStarts=len(starts),orderedMaps=len(paths),distinctQuestions=len(set.union(*sets)),
            commonQuestions=' '.join(sorted(set.intersection(*sets)))))
    for name,items in [('visits',visits),('friction',reports),('runs',rows),('packets',packets)]:table(review/(name+'.csv'),items)
    totals={k:sum(x[k] for x in rows) for k in list(rows[0])[3:]}
    totals.update(distinctQuestions=len(set(r['question'] for r in visits)),distinctArrows=len({r['edge'] for r in visits if r['edge']}),
                  runsWithFlags=sum(r['flags']>0 for r in rows),runsWithFriction=sum(r['friction']>0 for r in rows),
                  sameFirst=sum(r['distinctStarts']==1 for r in packets),runsWithForks=sum(r['forks']>0 for r in rows),
                  runsWithLoops=sum(r['loops']>0 for r in rows))
    print(totals)
    write(review/'navigation.json',totals)
    write(review/'flags.json',flags)
    return runs,flags

if __name__=='__main__':compare(Path(sys.argv[1]))
