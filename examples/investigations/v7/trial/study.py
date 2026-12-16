"""Compare frozen maps, with the same tests for both arms. No route generation."""
import csv,hashlib,json,sys
from collections import Counter
from pathlib import Path
from mask import hashcode,read

home=Path(__file__).resolve().parent
inputs=home/'inputs'
arms={'6':'ABCD','7':'EFGH'}
def short(k):return k.rsplit(':',1)[-1]
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def table(p,rows):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def pin(root,manifest):
    for s in manifest.read_text().splitlines():
        digest,name=s.split()
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
def index(rows):
    result={x['id']:x for x in rows}
    assert len(rows)==len(result)
    return result
def valid(n,limit):return type(n) is int and 0<n<=limit
def graph(v):return read(home.parents[1]/('v'+v)/'shared/core.definition.json')
def edge_index(g):
    return {(short(t['sourceQuestionId']),t['guardOutcome'],short(t['targetQuestionId'])):t for t in g['transitions']}

roles={'matching-record':{'primary-match','independent-match','restored-event-match'},
       'validated-event':{'primary-validation','independent-validation','restored-provenance','restored-corroboration'}}
def audit(m,entries,edges,steps,ids):
    paths={0:[]};good={0:True}
    for i,s in enumerate(steps,1):
        warnings=[];p=s['from'];q=s['q'];a=s['a']
        deps=s['deps']
        if q not in m or a not in ('yes','no','unknown'):warnings.append('Invalid question or answer')
        if not s['refs'] or set(s['refs'])-ids:warnings.append('Missing or invalid exhibit')
        if any(not valid(d,i-1) for d in deps) or len(deps)!=len(set(deps)):warnings.append('Invalid dependency')
        proofs=[steps[d-1]['q'] for d in deps if valid(d,i-1) and steps[d-1]['a']=='yes']
        edge=None
        if p==0:
            if q not in entries:warnings.append('Unavailable entry')
            for k in m.get(q,{}).get('resumePrerequisites',[]):
                if not any(m.get(proof,{}).get('domain')==m[q]['domain'] and
                    (m[proof]['source']['references'] or [{}])[0].get('rule') in roles[k] for proof in proofs):
                    warnings.append('Missing resume proof '+k)
        elif not valid(p,i-1):warnings.append('Invalid parent')
        else:
            source=steps[p-1]
            edge=edges.get((source['q'],source['a'],q))
            if edge is None:warnings.append('No such arrow for this answer')
            elif (need:=edge['metadata'].get('requiresIndependentMatch')) and short(need) not in proofs:
                warnings.append('Missing independent match')
        prior=paths.get(p,[])
        paths[i]=prior+[q]
        good[i]=not warnings and good.get(p,False) and all(good.get(k,False) for k in deps)
        yield dict(step=i,question=q,answer=a,parent=p,edge=short(edge['id']) if edge else '',
            newArrow=int(bool(edge and edge['metadata'].get('introduced'))),loop=int(q in prior),valid=int(good[i]),
            flags=' | '.join(warnings),deps=' '.join(map(str,deps)),exhibits=' '.join(s['refs']),claim=s['claim'])

def study(out):
    out.mkdir(parents=True,exist_ok=True)
    pin(inputs,inputs/'frozen.sha256')
    source=home/'observations'
    pin(source,source/'submissions.sha256')
    evidence=index(read(inputs/'evidence.json'))
    key=index(read(inputs/'key.json'))
    assert len(evidence)==10 and set(key)==set(evidence)
    visits=[];reports=[];findings=[];rows=[];maps={};summaries={};paths=[];prompts={}
    for v,agents in arms.items():
        g=graph(v)
        m={short(q['id']):q['metadata'] for q in g['questions']}
        prompts[v]={short(q['id']):q['prompt'] for q in g['questions']}
        edges=edge_index(g)
        entries=set(map(short,g['entryQuestionIds']))
        for agent in agents:
            maps[agent]=cases=index(read(source/(agent+'.json')))
            assert set(cases)==set(evidence)
            for cid,case in cases.items():
                base=dict(version=v,agent=agent,packet=cid)
                ids={ex['id'] for ex in evidence[cid]['exhibits']}
                steps=case['steps']
                assert steps
                records=list(audit(m,entries,edges,steps,ids))
                for s,z in zip(steps,records,strict=True):
                    visits.append(dict(**base,**z))
                    s.update(flags=z['flags'] or ('' if z['valid'] else 'Check prior route'),new=z['newArrow'])
                for b in case['stuck']:
                    n=b['at']
                    assert valid(n,len(steps))
                    s=steps[n-1]
                    reports.append(dict(**base,at=n,question=s['q'],answer=s['a'],wanted=b['wanted'],reason=b['why']))
                linked=0;gaps=0;outside=0
                for j,f in enumerate(case['findings'],1):
                    via=f.get('via',[])
                    reasons=[]
                    if not via:reasons.append('No step cited');outside+=1
                    if len(set(via))!=len(via) or any(not valid(n,len(steps)) or not records[n-1]['valid'] for n in via):
                        reasons.append('Invalid supporting visit or path')
                    available=set().union(*(set(steps[n-1]['refs']) for n in via if valid(n,len(steps))))
                    if not f['refs'] or set(f['refs'])-ids:reasons.append('Missing or invalid exhibit')
                    elif via and set(f['refs'])-available:reasons.append('Exhibit missing from cited steps');gaps+=1
                    if f['a'] not in ('yes','no','unknown'):reasons.append('Invalid answer')
                    linked+=not reasons
                    f['flags']=' | '.join(reasons)
                    findings.append(dict(**base,finding=j,claim=f['claim'],answer=f['a'],via=' '.join(map(str,via)),
                        refs=' '.join(f['refs']),linked=int(not reasons),flags=f['flags']))
                parents=Counter(s['from'] for s in steps)
                case['summary']=r=dict(**base,visits=len(steps),entries=parents[0],moves=len(steps)-parents[0],
                     arrows=sum(bool(s['edge']) for s in records),badSteps=sum(bool(s['flags']) for s in records),
                     newMoves=sum(s['newArrow'] for s in records),loops=sum(s['loop'] for s in records),
                     forks=sum(p!=0 and k>1 for p,k in parents.items()),findings=len(case['findings']),linked=linked,
                     outside=outside,exhibitGaps=gaps,obstacles=len(case['stuck']),affected=int(bool(case['stuck'])))
                rows.append(r)
        runs=[r for r in rows if r['version']==v]
        selected=[r for r in visits if r['version']==v]
        summaries[v]={k:sum(r[k] for r in runs) for k in list(runs[0])[3:]}
        summaries[v].update(runs=len(runs),uniqueQuestions=len({s['question'] for s in selected}),
            uniqueEdges=len({s['edge'] for s in selected if s['edge']}),
            uniqueNewEdges=len({s['edge'] for s in selected if s['newArrow']}),
            withNewEdges=sum(r['newMoves']>0 for r in runs),withLoops=sum(r['loops']>0 for r in runs),
            withForks=sum(r['forks']>0 for r in runs))
    for cid in evidence:
        row={'packet':cid}
        for v,agents in arms.items():
            trials=[maps[p][cid] for p in agents]
            summary=[r['summary'] for r in trials]
            row.update({k+v:sum(r[k] for r in summary) for k in ('affected','obstacles','linked','findings','badSteps','newMoves')})
            row['starts'+v]=' '.join(t['steps'][0]['q'] for t in trials)
        paths.append(row)
    for name,data in [('runs',rows),('visits',visits),('obstacles',reports),('findings',findings),('packets',paths)]:
        table(out/(name+'.csv'),data)
    write(out/'navigation.json',summaries)
    print(summaries)
    return dict(summary=summaries,runs=maps,key=key,evidence=evidence,prompts=prompts,arms=arms)

if __name__=='__main__':study(Path(sys.argv[1]))
