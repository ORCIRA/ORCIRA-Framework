"""Evaluate source, route, follow-up, unrelated lead and per-link agreement separately."""
from dispatch import D,Q,E,short,P1,panels,source
from collections import Counter
from pathlib import Path
import json,csv,sys

def table(p,rows):
    with p.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def read_answers(p):
    data={}
    for line in p.read_text().splitlines():
        if not line.strip():continue
        n,a,q,v,basis=line.split('\t',4)
        n=int(n)
        assert n not in data and a in ['y','n','u'] and basis.strip() and (
            (q=='-' and v=='-') or (q!='-' and v in ['y','n','u'])),(p,n)
        data[n]=(a,q,v,basis)
    assert set(data)==set(range(1,119)),(p,set(range(1,119))-data.keys())
    return data
def score(folder):
    folder.mkdir(parents=True,exist_ok=True)
    records=source()
    guards={(short(e['sourceQuestionId']),e['guardOutcome'][0],short(e['targetQuestionId'])) for e in E.values()}
    results=[]; cases={k:{} for k in P1}
    for i,items in sorted(panels().items()):
        answers=read_answers(D/'observations'/f'R{i}.tsv')
        for n,(k,mode,s,first,new) in enumerate(items,1):
            a,q,v,basis=answers[n]
            unrelated=mode=='decoy'
            expect=P1[k]
            valid=q=='-' or (s,a,q) in guards
            parent=a==expect['answer'][0]
            select=q==('-' if unrelated else expect['target'])
            right=v==('-' if unrelated else mode[0])
            item=dict(reader=i,row=n,id=k,condition=mode,source=s,expected=expect['answer'][0],
                given=a,target=q,answer=v,reason=basis,sourceAgrees=parent,allowed=valid,
                targetAgrees=select,full=valid and parent and select and right,recordA=first,recordB=new)
            results.append(item)
            cases[k][mode]=item
    assert len(results)==944 and all(len(c)==4 for c in cases.values())
    assessments=[]
    for k,rows in cases.items():
        p=records[k]
        linked=[rows[v] for v in ('yes','no','unknown')]
        assessments.append(dict(id=k,scope=P1[k]['scope'],author=p['recommend'],reason=p['finding'],
            source=sum(r['sourceAgrees'] for r in linked),selected=sum(r['targetAgrees'] for r in linked),
            exact=sum(r['full']for r in linked),decoyRejected=rows['decoy']['targetAgrees'],
            allFour=all(r['full']for r in rows.values()),misses=' '.join(v for v,r in rows.items() if not r['full'])))
    table(folder/'decisions.csv',results);table(folder/'per-link.csv',assessments)
    def stats(items):
        return dict(rows=len(items),**{k:sum(r[k]for r in items) for k in ['sourceAgrees','allowed','targetAgrees','full']},
            correctWhenSelected=sum(r['targetAgrees'] and r['answer']==r['condition'][0] for r in items if r['condition']!='decoy'))
    linked=[r for r in results if r['condition']!='decoy']
    totals=dict(byCondition={v:stats([r for r in results if r['condition']==v])for v in ('yes','no','unknown','decoy')},
        linked=stats(linked),distinctReaders=8,allFour=sum(r['allFour']for r in assessments),
        exact=dict(Counter(r['exact'] for r in assessments)),selected=dict(Counter(r['selected']for r in assessments)),
        author=dict(Counter(r['author']for r in assessments)),unsupported=sum(not r['allowed'] for r in results))
    (folder/'score.json').write_text(json.dumps(totals,indent=2)+'\n')
    print(totals)
    return {r['id']:r for r in assessments}
if __name__=='__main__':score(Path(sys.argv[1]))
