"""Combine blinded decisions with the versioned route manifest. Preserve raw scores."""
from author import HOME,BASE,VERSION,RETIRED,NEW,START,baseline,build,analyze,triple,short
from catalog import name
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import csv,json,sys
def read(p):return json.loads(p.read_bytes())
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
def save(p,data):
    with p.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader();w.writerows(data)
def main(out):
    g=build();v9=baseline()
    for manifest in sorted((HOME/'trial').glob('input*.sha256')):
        for line in manifest.read_text().splitlines():
            h,k=line.split('  ',1)
            assert sha256((HOME/k).read_bytes()).hexdigest()==h,k
    before={short(e['id']):e for e in v9['transitions']}
    after={short(e['id']):e for e in g['transitions']}
    qs={short(q['id']):q for q in g['questions']}
    assert set(before)-set(after)==set(RETIRED)
    review={x['id']:x for x in rows(HOME/'trial/backlog.csv')}
    early={r['id']:r for r in rows(out/'trial/per-link.csv')}
    late={r['id']:r for r in rows(out/'long/decisions.csv')}
    paired=rows(out/'long/paired.csv')
    follow={x['id']:x for x in paired if x['phase']!='control'}
    conflicts=read(HOME/'trial/review/conflicts.json')
    assert set(early).isdisjoint(late) and set(early)|set(late)==set(review)
    assert set(conflicts)=={k for k,x in late.items() if x['exact']=='False'}
    assert set(follow)=={k for k,x in late.items() if x['verdict']=='-'}|set(conflicts)
    case=Counter();visits=Counter()
    for f in sorted((HOME/'trial/open/after').glob('W*.json')):
        steps=read(f)['steps']
        for x in steps:
            visits[x['q']]+=1
            if x['from']:
                s=steps[x['from']-1]
                case['-'.join([s['q'],s['a'],x['q']])]+=1
    assert set(case)<=set(after)
    examples=defaultdict(list)
    for r in rows(out/'trial/decisions.csv'):
        examples[r['id']].append([r['condition'],r['recordA'],r['recordB'],r['given'],r['target'],r['answer'],r['reason']])
    for r in [*late.values(),*paired]:
        examples[r['id']].append([r.get('phase','first'),r['record'],r['follow'],r['given'],r['nextId'],r['answer'],r['basis']])
    contrast=[]
    focus=read(HOME/'trial/contrast/examples.json')
    for reader in [1,2]:
        replies=(HOME/'trial/contrast'/f'R{reader}.tsv').read_text().splitlines()
        assert len(replies)==len(focus)==6
        for i,row in enumerate(replies):
            n,a,q,v,basis=row.split('\t',4)
            idx=i if reader==1 else 5-i
            assert i+1==int(n) and basis.strip()
            first,new,target,verdict=focus[idx]
            contrast.append(dict(reader=reader,item=idx+1,expected=target,expectedResult=verdict,given=a,
                nextId=q,answer=v,exact=(a,q,v)==('y',target,verdict),basis=basis,first=first,new=new))
            if target=='Q2': examples['Q149-yes-Q2'].append(['focus',first,new,a,q,v,basis])
    save(out/'contrast.csv',contrast)
    ledger=[];nodes={};edges={};touched=Counter();seen=set()
    for k,e in (before|after).items():
        s,a,t=triple(e)
        m=e['metadata'];detail=early.get(k)or late.get(k)or {}
        changed=('retired' if k in RETIRED else 'added' if k not in before else 'narrowed' if m.get('leadTest')
                 else 'updated' if e!=before[k] else 'retained')
        blind='priority' if k in early else 'extended' if k in late else ''
        selected=any(v[3]==a[0] and v[4]==t for v in examples[k])
        if selected:seen.add(k)
        if blind:touched.update((s,t))
        disputed=k in conflicts or any(r['id']==k and r['exact']=='False' for r in paired)
        info=conflicts.get(k,{})
        row=dict(id=k,source=s,answer=a,target=t,decision=changed,action=RETIRED.get(k,m['leadBasis']),
             scope=m['scopeRule'],premise=m.get('leadTest',''),blind=blind,observations=len(examples[k]),
             selectedInStudy=selected,firstMatches=detail.get('allFour',detail.get('exact','')),
             repeatMatches=follow.get(k,{}).get('exact',''),review=info.get('remedy',''),
             authorReason=detail.get('reason',detail.get('gate','')),openMapVisits=case[k])
        ledger.append(row)
        if k in after:edges[k]=dict(change=changed,trial=case[k],examples=examples[k],review=info.get('remedy',''),flag=disputed)
    save(out/'connections.csv',ledger)
    audit=[]
    for k,q in qs.items():
        mode='linked' if q['id']not in g['entryQuestionIds'] else 'resume' if q['metadata'].get('resumePrerequisites') else 'fresh'
        nodes[k]=dict(change='added' if k in NEW else 'updated' if k in START or k in ['distinct','inventory','operator','received','recovery'] else 'retained',
            trial=visits[k],examples=touched[k])
        audit.append(dict(id=k,group=name(q),prompt=q['prompt'],domain=q['metadata']['domain'],entry=mode,
            reviewedIncidentLinks=touched[k],openMapVisits=visits[k],usage=q['metadata']['usage']))
    save(out/'questions.csv',audit)
    report=dict(before=analyze(v9),after=analyze(g),decisions=dict(Counter(r['decision']for r in ledger)),
        contrastMatches=sum(r['exact'] for r in contrast),beforeContrast=sum(any(v[0]!='focus' and v[3]==r['answer'][0] and v[4]==r['target'] for v in examples[k]) for k,r in review.items()),
        linksTested=len(review),selected=len(seen),noMatchingSelection=sorted(set(review)-seen),
        newLinksUsedInOpenMaps=len(set(case)-set(before)),allLinksUsedInOpenMaps=len(case),
        conditions=sum('leadTest'in e['metadata'] for e in after.values()))
    assert len(review)==1042 and len(early)==236
    assert report['conditions']==sum(1 for e in after.values()if e['metadata'].get('leadTest'))
    print(report)
    (out/'review.json').write_text(json.dumps(report,indent=2)+'\n')
    template=(HOME/'explorer.html').read_text()
    payload=json.dumps(dict(graph=g,nodes=nodes,edges=edges),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    assert template.count('__DATA__')==1
    (out/'ORCIRA-Core.html').write_text(template.replace('__DATA__',payload))
if __name__=='__main__':main(Path(sys.argv[1]))
