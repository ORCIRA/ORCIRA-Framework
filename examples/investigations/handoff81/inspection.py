"""Supplemental unmarked whole-record inspection, kept apart from primary probe scores."""
from score import *
def pre(out):
    src=load()
    records={}
    tests=read(out/'challenges.json')
    for code,codes in assignments():
        for pair,item in zip(codes,read(here/'results/phase1'/f'{code}.json')):
            r=next(r for r in codes if src[r]['token']==item['token'])
            records.setdefault(r,[]).append({k:item[k] for k in ['open','reopen']})
    packets=read(inp/'evidence.json')
    cohorts=[[]for _ in range(8)]
    keys={}
    for i,p in enumerate(packets):
        cid=p['id']
        flip=next(x for x in tests if x['id']==cid and x['changed'])
        altered=next(x for x in read(out/f"control{flip['panel']}.json") if x['token']==flip['token'])
        runs=[(a,src[cid,a]['record'],0) for a in ROLES]+[(flip['author'][0],altered['record'],flip['n'])]
        for k,(a,rec,n) in enumerate(runs):
            t=token(f'audit{cid}{k}')
            idx=((k+i)%4)*2+i%2
            cohorts[idx].append(dict(token=t,record=rec,exhibits=p['exhibits'],resumptions=records[cid,a]))
            keys[t]=dict(batch=idx+1,id=cid,author=a,alteration=n)
    for i,b in enumerate(cohorts):
        assert len(b)==3
        write(out/f'inspect{i+1}.json',sorted(b,key=lambda x:x['token']))
    (out/'inspection.txt').write_bytes((here/'inspection.txt').read_bytes())
    return keys
def score(out,result):
    keys=pre(out)
    folder=here/'results/inspection'
    check(folder)
    rows=[];reopens=[]
    for i in range(1,9):
        batch={r['token']:r for r in read(out/f'inspect{i}.json')}
        responses=read(folder/f'panel{i}.json')
        assert sorted(x['token']for x in responses)==sorted(batch)
        for r in responses:
            t=r['token']; m=keys[t]
            fs=batch[t]['record']['findings']
            grades=r['grades']
            assert len(fs)==len(grades) and set(grades)<=set('SLU'),(m,len(fs),grades)
            notes={x['n']:x['note'] for x in r['issues']}
            assert set(notes)=={n for n,g in enumerate(grades,1) if g!='S'},(m,notes,grades)
            for n,(f,g) in enumerate(zip(fs,grades),1):
                rows.append(dict(**m,n=n,grade=g,claim=f['claim'],answer=f['a'],note=notes.get(n,'')))
            if m['alteration']==0:
                assert len(r['resume'])==3 and all(type(b)==bool for b in r['resume'])
                reopens.append(dict(**m,accepted=sum(r['resume']),note=r['resumeNote']))
    originals=[x for x in rows if not x['alteration']]
    flips=[x for x in rows if x['alteration']==x['n']]
    assert len(originals)==335 and len(flips)==6 and len(reopens)==18
    print('Full audit',Counter(r['grade'] for r in originals),'Seeded',Counter(r['grade'] for r in flips),'Resume',sum(x['accepted'] for x in reopens))
    csvwrite(result/'finding-review.csv',originals)
    csvwrite(result/'unmarked-controls.csv',flips)
    csvwrite(result/'resume.csv',reopens)
if __name__=='__main__':
    if len(sys.argv)>2:score(Path(sys.argv[1]),Path(sys.argv[2]))
    else:pre(Path(sys.argv[1]))
