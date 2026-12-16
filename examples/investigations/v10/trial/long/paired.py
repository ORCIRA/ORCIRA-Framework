"""Paired opportunities on the 200 negative controls plus clarified repeats and masked controls."""
from study import H,probes,backlog,NINE,E,Q,short,table,digest
from pathlib import Path
from collections import Counter
import sys,shutil,json
R=H/'recheck'
def extra():
    original=probes()
    need={k for k,r in original.items() if r['verdict']=='-'}
    items={}
    for i in range(1,6):
        for p in json.loads((R/'source'/f'C{i}.json').read_bytes()):
            k=p['id']
            assert k in need and k not in items and p['verdict'] in ['y','n','u'] and original[k]['follow']!=p['follow'],p
            items[k]=dict(p,phase='paired')
    assert set(items)==need and len(need)==200
    for k,text in [
        ('Q5-yes-Q12','A separately operated backup journal independently records final deposits to B60. Its signed search of the complete hour found M646 and M649 only.'),
        ('delivery-yes-relation','A separate courier event and sealed depot entry identify D81 at 09:16. The unique tamper tag binds the unloading event to consignment C795, excluding a second consignment.')]:
        items[k]=dict(original[k],phase='clarified',follow=text)
    for k,text in [
        ('Q169-yes-Q279','App913 attributes request R913 at 09:21 to background rendering only if signed process history shows a batch parent and excludes a browser. Verified lineage shows that parent and excludes browsers.'),
        ('Q200-unknown-Q268','The official-build test for P751 on H751 at 09:15 requires a release digest. The manifest is partial and P751 lacks a digest. A local variant remains possible.')]:
        items[k]=dict(original[k],phase='clarified',record=text)
    negative=sorted(need,key=lambda s:digest('control/'+s))[:20]
    positives=sorted(items.values(),key=lambda p:digest('paired/'+p['id']))
    groups=[positives[i::4]for i in range(4)]
    for k in negative:
        i=min([i for i in range(4) if all(p['id']!=k for p in groups[i])],key=lambda i:len(groups[i]))
        groups[i].append(dict(original[k],phase='control'))
    return {i+1:sorted(v,key=lambda p:digest('mix/'+p['id']))for i,v in enumerate(groups)}
def prepare(out):
    for i,group in extra().items():
        d=out/f'C{i}';d.mkdir(exist_ok=True,parents=True)
        for k in ['graph.json','task.txt']:
            shutil.copyfile(NINE if k.startswith('graph') else H.parent/k,d/k)
        sources={backlog[r['id']]['source'] for r in group}
        routes={}
        for e in E.values():
            s=short(e['sourceQuestionId'])
            if s in sources:routes.setdefault((s,e['guardOutcome'][0]),[]).append(short(e['targetQuestionId']))
        ids=sources.union(*(set(v)for v in routes.values()))
        (d/'routes.txt').write_text(''.join(f'{s} {a} '+ ' '.join(sorted(t))+'\n'for(s,a),t in sorted(routes.items())))
        (d/'index.tsv').write_text(''.join(f"{q}\t{Q[q]['prompt']}\n"for q in sorted(ids)))
        (d/'records.tsv').write_text(''.join(f"{n}\t{backlog[r['id']]['source']}\t{r['record']}\t{r['follow']}\n"for n,r in enumerate(group,1)))
        print(i,len(group))
def score(out):
    out.mkdir(exist_ok=True,parents=True)
    rows=[]
    for i,group in extra().items():
        answers={}
        for line in (R/'observations'/f'C{i}.tsv').read_text().splitlines():
            n,a,q,v,note=line.split('\t',4)
            assert int(n) not in answers and a in ['y','n','u'] and v in ['y','n','u','-'] and note.strip()
            answers[int(n)]=(a,q,v,note)
        assert set(answers)==set(range(1,len(group)+1))
        for n,r in enumerate(group,1):
            a,q,v,note=answers[n];e=backlog[r['id']]
            target='-'if r['phase']=='control'else e['target']
            rows.append(dict(reader=i,row=n,**r,expected=e['answer'][0],given=a,nextId=q,answer=v,basis=note,
              exact=a==e['answer'][0]and q==target and v==r['verdict']))
    table(out/'paired.csv',rows)
    stats={k:dict(rows=len(v),exact=sum(r['exact'] for r in v)) for k in ('paired','clarified','control')
           for v in [[r for r in rows if r['phase']==k]]}
    (out/'paired.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)
    return rows
if __name__=='__main__':(prepare if '--prepare'in sys.argv else score)(Path(sys.argv[1]))
