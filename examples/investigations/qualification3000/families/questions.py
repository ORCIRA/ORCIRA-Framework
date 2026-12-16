from pathlib import Path
import json,sys

def need(test,message):
    if not test:raise ValueError(message)

def parse(folder,mode):
    mapping=mode=='map'
    name={'map':'decisions','first':'plans','follow':'additions'}[mode]
    sizes=json.loads((folder/'sizes.json').read_bytes())
    rows=(folder/(name+'.txt')).read_text().splitlines()
    need(len(sizes)==len(rows),'row count')
    parsed={}
    for i,((tag,size),line) in enumerate(zip(sizes,rows),1):
        t,*values=[x.strip() for x in line.split('|')]
        need(t==tag and values and all(values),'format '+str(i))
        if mapping:
            a,b,s,note=values
            need(s in ('clear','missing','unsure') and len(note)>=12,'missing disposition or brief reason')
            entries=[]
            for v,n in zip((a,b),size[1:]):
                indexes=list(map(int,v.split(',')))
                need(len(indexes)==size[0] and all(0<=k<=n for k in indexes),'indexes '+str(i))
                entries.append(indexes)
            parsed[t]=dict(matches=entries,status=s)
        else:
            need(values==['-'] or all(len(q)>=8 for q in values),'missing question')
            parsed[t]=[] if values==['-'] else values
    return parsed

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'first'
    rows=parse(Path.cwd(),mode)
    print(len(rows),'rows',sum(v['status']!='clear' if mode=='map' else len(v) for v in rows.values()))
