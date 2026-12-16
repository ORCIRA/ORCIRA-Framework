"""Exploratory summary retention. The original scored study is unchanged."""
from score import *
def setup(out):
    out.mkdir(parents=True,exist_ok=True)
    sources=load(); b=here/'results/briefs'; g=here/'results/brief-coding'
    for f in ['brief.txt','brief-key.txt']:(out/f).write_bytes((here/f).read_bytes())
    blind={}
    for i,(_,codes) in enumerate(list(assignments())[:3],1):
        batch=[]
        for k in codes:
            original=sources[k]
            t=token('short'+original['token'])
            batch.append(dict(token=t,record=original['record'],prompts=original['prompts']))
            blind[t]=k
        write(out/f'brief{i}.json',batch)
    assert len(blind)==18
    return sources,blind,b,g
def prepare(out):
    sources,blind,b,g=setup(out)
    check(b)
    summaries={}
    for i in range(1,4):
        z=read(b/f'short{i}.json')
        assert sorted(x['token'] for x in z)==sorted(x['token'] for x in read(out/f'brief{i}.json'))
        summaries.update({x['token']:x['summary'] for x in z})
    for i in range(1,7):
        items=[dict(token=t,summary=summaries[t],questions=sources[k]['questions']) for t,k in blind.items() if k[0]==f'D{i:02}']
        write(out/f'judge{i}.json',sorted(items,key=lambda x:x['token']))
    return sources,blind,b,g,summaries
def score(out,result):
    sources,blind,b,g,summaries=prepare(out)
    check(g)
    expected={p['id']:p['facts']for p in read(inp/'key.json')}
    ref={x['token']:x for p in (here/'results/reference').glob('ref?.json') for x in read(p)}
    rows=[]
    for i in range(1,7):
        z=read(g/f'judge{i}.json')
        assert sorted(x['token'] for x in z)==sorted(x['token'] for x in read(out/f'judge{i}.json'))
        for x in z:
            t=x['token']; cid,a=k=blind[t]
            rec=sources[k]
            words=len(summaries[t].split())
            locs=re.findall(r'\b[FS][1-9]\d*\b',summaries[t])
            for n,(answer,f,q) in enumerate(zip(x['answers'],expected[cid],ref[rec['token']]['answers'],strict=True),1):
                assert answer in ['yes','no','unknown','unstated']
                rows.append(dict(id=cid,author=a,number=n,token=t,claim=f['claim'],sender=q['a'],summaryAnswer=answer,
                    evidence=f['a'],explicitMatch=answer==q['a']!='unstated',matchesKey=answer==f['a'],
                    words=words,numberedRefs=len(locs),validRefNumbers=sum(anchor(rec['record'],s) for s in locs),note=x['note']))
    assert len(rows)==54
    csvwrite(result/'shift-summaries.csv',rows)
    archive=[dict(id=cid,author=a,token=t,text=summaries[t],
            answers=[r['summaryAnswer'] for r in rows if r['token']==t],
            note=next(r['note'] for r in rows if r['token']==t)) for t,(cid,a) in blind.items()]
    write(result/'summaries.json',archive)
    print('Summary lengths',min(x['words'] for x in rows),max(x['words'] for x in rows))
    print('Retention',Counter((r['sender'],r['summaryAnswer']) for r in rows))
    print('Complete',sum(n==3 for n in Counter(x['token'] for x in rows if x['matchesKey']).values()))
if __name__=='__main__':
    out=Path(sys.argv[1])
    if len(sys.argv)==2:setup(out)
    elif sys.argv[2]=='--judge':prepare(out)
    else:score(out,Path(sys.argv[2]))
