"""Harder probe, one observation per remaining branch. See the accompanying trial protocol."""
from pathlib import Path
from collections import Counter
import json,sys,shutil
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent))
from dispatch import D,P1,backlog,E,Q,NINE,short,digest
from score import table
def probes():
    items={}
    for i in range(1,6):
        for p in json.loads((H/'source'/f'B{i}.json').read_bytes()):
            k=p['id']
            assert k not in items and p['verdict'] in ['y','n','u','-'] and p['judgment'] in ['keep','narrow','remove'],p
            assert all(p[f].strip() for f in ('record','follow','gate'))
            items[k]=p
    assert set(items)==set(backlog)-set(P1)
    assert len({(p['record'],p['follow'])for p in items.values()})==len(items)
    return items
def assign():
    ps=probes()
    keys=sorted(ps,key=lambda s:digest('long/'+s))
    return {i+1:[ps[k] for k in keys[i::8]] for i in range(8)}
def prepare(out):
    for i,items in assign().items():
        p=out/f'L{i}'
        p.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(NINE,p/'graph.json')
        (p/'task.txt').write_text((D/'task.txt').read_text()+'\nUse the supplied source ID for each record. There are '+str(len(items))+' rows. In particular distinguish unresolved observations within a confirmed scope from observations that lack a specific tie to that scope.\n')
        ss=set();rows=[]
        for n,x in enumerate(items,1):
            s=backlog[x['id']]['source'];ss.add(s)
            rows.append('\t'.join([str(n),s,*[' '.join(x[f].split())for f in ('record','follow')]])+'\n')
        (p/'records.tsv').write_text(''.join(rows))
        routes={}
        for e in E.values():
            k=short(e['sourceQuestionId'])
            if k in ss:routes.setdefault((k,e['guardOutcome'][0]),[]).append(short(e['targetQuestionId']))
        keys=ss.union(*(set(v)for v in routes.values()))
        (p/'routes.txt').write_text(''.join(f'{s} {a} '+ ' '.join(sorted(t))+'\n'for(s,a),t in sorted(routes.items())))
        (p/'index.tsv').write_text(''.join(f"{q}\t{Q[q]['prompt']}\n"for q in sorted(keys)))
def study(out):
    out.mkdir(exist_ok=True,parents=True)
    guards={(short(e['sourceQuestionId']),e['guardOutcome'][0],short(e['targetQuestionId'])) for e in E.values()}
    rows=[]
    for i,items in assign().items():
        replies={}
        for line in (H/'observations'/f'L{i}.tsv').read_text().splitlines():
            if not line.strip():continue
            n,a,q,v,note=line.split('\t',4);n=int(n)
            assert n not in replies and a in ('y','n','u') and note.strip() and ((q=='-' and v=='-')or (q!='-'and v in ('y','n','u'))),(i,line)
            replies[n]=a,q,v,note
        assert set(replies)==set(range(1,len(items)+1)),i
        for n,r in enumerate(items,1):
            a,q,v,note=replies[n]
            e=backlog[r['id']];s=e['source']
            target='-' if r['verdict']=='-' else e['target']
            valid=q=='-' or (s,a,q)in guards
            rows.append(dict(reader=i,row=n,**r,source=s,expected=e['answer'][0],given=a,nextId=q,answer=v,basis=note,
                sourceAgrees=a==e['answer'][0],targetAgrees=q==target,allowed=valid,
                exact=valid and a==e['answer'][0]and q==target and v==r['verdict']))
    def stats(rows):
        return dict(n=len(rows),**{k:sum(r[k] for r in rows)for k in ['sourceAgrees','targetAgrees','allowed','exact']})
    statsAll=dict(all=stats(rows),linked=stats([r for r in rows if r['verdict']!='-']),
        **{v:stats([r for r in rows if r['verdict']==v]) for v in ['y','n','u','-']},judgments=dict(Counter(r['judgment']for r in rows)))
    table(out/'decisions.csv',rows)
    table(out/'disagreements.csv',[r for r in rows if not r['exact']]) if not all(r['exact']for r in rows) else None
    (out/'score.json').write_text(json.dumps(statsAll,indent=2)+'\n')
    print(statsAll)
    return {r['id']:r for r in rows}
if __name__=='__main__':(prepare if '--prepare'in sys.argv else study)(Path(sys.argv[1]))
