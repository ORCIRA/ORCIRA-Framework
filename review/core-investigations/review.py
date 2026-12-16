"""Run from the framework root with Python 3.10+ and Node 24. Never overwrite the source graph."""
from pathlib import Path
from hashlib import sha256
import csv, json, subprocess, sys
from collections import Counter, defaultdict
from candidate import build, PREFIX, EFFECT, OUTCOMES
from trials import trial

root = Path.cwd()
base = root/'examples/investigations/v3'
here = Path(__file__).resolve().parent
dest = Path(sys.argv[1]).resolve()
if not __debug__:
    raise RuntimeError('Run without -O. Review checks use assertions.')
if dest==root or dest.is_relative_to(base) or dest.is_relative_to(here):
    raise ValueError('Choose an output directory separate from review sources and the pinned examples.')
def read(file):
    return json.loads(file.read_bytes())
def write(file, obj, compact=False):
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text(json.dumps(obj,ensure_ascii=False,**({'separators':(',',':')} if compact else {'indent':2}))+'\n')
def hashfile(p):
    return sha256(p.read_bytes()).hexdigest()
def run(file,*cmd):
    data=subprocess.check_output(cmd, text=True)
    (dest/file).write_text(data)
    return data

core = base/'core.definition.json'
assert hashfile(core)=='ab61b5283978fa4bc3bd4620b0748cdbbac2169215aa5e55239bda88278393bb'
v3=read(core)
for pin in v3['metadata']['sources'].values():
    assert hashfile(root/pin['path'])==pin['sha256']
criteria=read(root/'drafts/core/entry-evidence-criteria.json')['nodes']
source=read(root/'drafts/core/tensor.core.graph.json')
candidate=build(v3,criteria)
groups=['mail','identity','cloud','endpoint','services']
cases=[case for group in groups for case in read(here/(group+'.json'))]
trials=[trial(c) for c in cases]
assert len(trials)==20
old=dest/'baseline'
new=dest/'candidate'
old.mkdir(exist_ok=True,parents=True)
(old/core.name).write_bytes(core.read_bytes())
write(new/core.name,candidate,True)
for i,name in enumerate(groups):
    write(new/'fixtures'/(name+'.json'),trials[i*4:i*4+4])
for folder,fixtures in [(old,here),(new,new/'fixtures')]:
    data=json.loads(run(folder/'validation.json','node',here/'exchange.mjs',root,folder,folder/core.name,fixtures))
    print(folder.name,data['validated'],data['steps'],data['pin'],flush=True)

def csv_rows(path,rows):
    with path.open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
def inspect(g,scenarios,folder):
    q={x['metadata']['displayId']:x for x in g['questions']}
    ed={x['id'].removeprefix(PREFIX):x for x in g['transitions']}
    src={x['id']:x for x in source['edges']}
    roots={x.removeprefix(PREFIX) for x in g['entryQuestionIds']}
    starts={k for k in roots if not criteria.get(k,{}).get('resumePrerequisites')}
    assert len(q)==len(g['questions']) and len(ed)==len(g['transitions'])
    assert roots <= q.keys()
    for k,item in q.items():
        assert item['id']==PREFIX+k and set(item['assessmentCriteria'])==set(OUTCOMES)
        if k in criteria:
            assert criteria[k]['predicate']==item['prompt']
            if g is candidate:
                assert item['metadata'].get('resumePrerequisites',[])==criteria[k].get('resumePrerequisites',[])
    out=defaultdict(list)
    inc=Counter()
    for k,e in ed.items():
        s=e['sourceQuestionId'].removeprefix(PREFIX)
        t=e['targetQuestionId'].removeprefix(PREFIX)
        a=e['guardOutcome']
        assert k==f'{s}-{a}-{t}' and s in q and t in q and a in OUTCOMES
        out[s].append((a,t))
        inc[t]+=1
        if k in src:
            assert e['metadata']['sourceEdgeId']==k
    assert src.keys()<=ed.keys()
    assert all({a for a,t in l}==set(OUTCOMES) for l in out.values())
    def reach(ids):
        seen=set(ids)
        todo=list(ids)
        while todo:
            for a,t in out.get(todo.pop(),[]):
                if t not in seen:
                    todo.append(t)
                    seen.add(t)
        return seen
    primaries=['Q'+str(i) for i in range(1,8)]
    primary=reach(primaries)
    assert all(reach([k])==primary for k in primaries)
    fresh=reach(starts)
    assert reach(roots)==q.keys()
    # Verify materialized records step for step, including provenance of each parent selection.
    byNode=defaultdict(set)
    byEdge=defaultdict(set)
    rootCases=[]
    distribution=Counter()
    per=[]
    for case in scenarios:
        cid=case['id']
        record=read(folder/(cid+'.record.json'))
        assert record['definitionReferences'][0]['sha256']==hashfile(folder/core.name)
        byType=lambda t:[e for e in record['entries'] if e['type']==t]
        visits, decisions, assessments, obs=map(byType,['QuestionInstance','Decision','Assessment','Observation'])
        paths=[s['transitionId'].removeprefix(PREFIX) for d in decisions for s in d.get('selections',[])]
        assert len(visits)==len(decisions)==len(assessments)==len(obs)==len(case['steps'])
        assert len(paths)==sum(1 for s in case['steps'] if s['from'])
        counts=Counter()
        for i,(step,visit,d,a,o) in enumerate(zip(case['steps'],visits,decisions,assessments,obs)):
            k=step['q']
            assert visit['questionId']==PREFIX+k and visit['id']==a['targetInstanceId']==d['targetInstanceId']
            assert d['selectedAssessmentId']==a['id'] and o['statement']==step['evidence'] and a['outcome']==step['answer']
            counts[a['outcome']]+=1
            byNode[k].add(cid)
            parent=step['from']
            if parent:
                p=case['steps'][parent-1]
                key='-'.join((p['q'],p['answer'],k))
                assert 0<parent<=i and key in ed and visit['origin']['originDecisionId']==decisions[parent-1]['id']
                assert dict(transitionId=PREFIX+key,targetInstanceId=visit['id']) in decisions[parent-1]['selections']
                byEdge[key].add(cid)
            else:
                assert k in roots and visit['origin']['kind']=='entry'
                rootCases.append([cid,k,k in starts])
            if g is candidate:
                for field in q[k]['parameters']:
                    assert field in visit['parameterBindings']
        distribution.update(counts)
        per.append(dict(id=cid,title=case['title'],start=' '.join(s['q'] for s in case['steps'] if not s['from']),
                     steps=len(visits),selections=len(paths),forks=sum(len(d.get('selections',[]))>1 for d in decisions),
                     **{k:counts[k] for k in OUTCOMES},gaps=len(case['gaps']),conclusion=case['conclusion']))
    if g is candidate:
        assert all(x[1] in primaries and x[2] for x in rootCases) and len(rootCases)==20
    def usage(cases):
        return ' '.join(sorted(cases))
    def endpoints(k):
        e=ed[k]
        return e['sourceQuestionId'].removeprefix(PREFIX),e['guardOutcome'],e['targetQuestionId'].removeprefix(PREFIX)
    nodeRows=[]
    for k,n in q.items():
        req=criteria.get(k,{})
        nodeRows.append(dict(id=k,title=n['metadata']['title'],domain=n['metadata']['domain'],
          entry='fresh' if k in starts else 'resume' if k in roots else 'route',
          entryEvidence=' '.join(req.get('resumePrerequisites',[])),fromSeven=k in primary,fromFresh=k in fresh,
          inbound=inc[k],outbound=len(out.get(k,[])),cases=usage(byNode.get(k,[])),prompt=n['prompt'],
          parameters=' '.join(n['parameters']),rule=req.get('rule',k),**n['assessmentCriteria']))
    edgeRows=[]
    for k,e in ed.items():
        s,a,t=endpoints(k)
        ext=src.get(k,{}).get('extensions',{})
        meta=e.get('metadata',{})
        edgeRows.append(dict(id=k,source=s,answer=a,target=t,fromSeven=s in primary,
             fromFresh=s in fresh,crossDomain=q[s]['metadata']['domain']!=q[t]['metadata']['domain'],
             family='source' if k in src else 'review' if meta.get('leadBasis') else 'v3',
             context='tensor:routeContext' in ext,lead='tensor:investigativeLead' in ext,
             adapter='tensor:contextAdapter' in ext,cases=usage(byEdge.get(k,[])),
             reason=meta.get('leadBasis',ext.get('tensor:routeContext',{}).get('meaning','See v3 composition instructions.'))))
    for file,rows in [('questions',nodeRows),('routes',edgeRows),('investigations',per)]:
        csv_rows(folder/(file+'.csv'),rows)
    share=lambda m:dict(sorted(((k,sorted(v)) for k,v in m.items() if len(v)>1),key=lambda p:(-len(p[1]),p[0])))
    d=dict(questions=len(q),routes=len(ed),primary=len(primary),fresh=len(fresh),starts=len(starts),resume=len(roots-starts),
           selected=sum(row['selections'] for row in per),uniqueQuestions=len(byNode),uniqueRoutes=len(byEdge),
           inheritedRoutes=len(byEdge.keys() & src.keys()),sharedQuestions=len(share(byNode)),sharedRoutes=len(share(byEdge)),
           forks=sum(row['forks'] for row in per),observations=sum(distribution.values()),outcomes=distribution,roots=rootCases,
           gaps=sum(row['gaps'] for row in per),nodeOverlap=share(byNode),routeOverlap=share(byEdge))
    write(folder/'metrics.json',d)
    print(folder.name,{k:v for k,v in d.items() if k not in ['roots','nodeOverlap','routeOverlap']},flush=True)
    return d, nodeRows,edgeRows

before,nodes,edges=inspect(v3,cases,old)
after,n2,e2=inspect(candidate,trials,new)
routeIds=lambda rows:{row['id'] for row in rows}
added=[x for x in e2 if x['id'] not in routeIds(edges)]
removed=[x for x in edges if x['id'] not in routeIds(e2)]
csv_rows(dest/'route-changes.csv',[dict(change='added',**r) for r in added]+[dict(change='retired',**r) for r in removed])
assert len(removed)==1 and removed[0]['cases']==''
assert all(f'{s}-{a}-{t}' in routeIds(e2) for s,t in EFFECT.items() for a in OUTCOMES)
assert all(f'{s}-{a}-{t}' not in routeIds(edges) for s,t in EFFECT.items() for a in ('no','unknown'))
# Preserve an explicit distinction between full structural checks and sample visits.
assert (before['primary'],before['fresh'],before['resume'])==(114,190,301)
assert (before['uniqueRoutes'],before['sharedRoutes'],before['uniqueQuestions'])==(120,42,94)
assert (after['primary'],after['questions'],after['routes'])==(137,633,1933)
assert (after['observations'],after['selected'],after['forks'])==(254,234,50)
assert (len(added),sum(bool(x['cases']) for x in added))==(120,38)
assert [c['id'] for c in cases]==[c['id'] for c in trials]
assert {x['id'] for x in n2[len(nodes):] if not x['cases']}==set()
write(dest/'changes.json',dict(newQuestions=n2[len(nodes):],added=added,removed=removed,
        newEntries=sorted(set(candidate['entryQuestionIds'])-set(v3['entryQuestionIds'])),
        metadataEdits=[a['metadata']['displayId'] for a,b in zip(v3['questions'],candidate['questions']) if a!=b]))
print('changed',len(added),len(removed),'new edges selected',sum(bool(x['cases']) for x in added),flush=True)
run('compatibility.json','node',here/'compare.mjs',dest)
run('guard-tests.json','node',here/'guards.mjs',root)
run('original-replay.txt','node',here/'replay.mjs',root)
run('topology.txt',sys.executable,'-B',here/'topology.py',root)
run('routing.txt',sys.executable,'-B',here/'routing.py',root)
run('semantics.json',sys.executable,'-B',here/'semantic.py')
run('groups.txt',sys.executable,'-B',here/'semantic.py','--groups')
run('questions.tsv',sys.executable,'-B',here/'semantic.py','--rows')

subprocess.run([sys.executable,'-B',here/'report.py',dest],check=True)
