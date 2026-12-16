from pathlib import Path
import json

def parse(folder):
    specs=json.loads((folder/'sizes.json').read_bytes())
    lines=(folder/'answers.txt').read_text().splitlines()
    result={}
    for pos,(code,n,live) in enumerate(specs,1):
        def need(ok):
            if not ok:raise ValueError('check packet position '+str(pos))
        need(lines)
        tag,*items=map(str.strip,lines.pop(0).split('|'))
        need(tag==code and len(items)==n and tag not in result)
        group=[]
        for j,item in enumerate(items,1):
            a,_,raw=item.partition(':')
            need(a in ['y','n','u'] and raw)
            sets=[] if raw=='-' and a=='u' else [''.join(sorted(z)) for z in raw.split(',')]
            need(all(t and set(t)<=set(live) and len(set(t))==len(t) for t in sets))
            need(len(set(sets))==len(sets) and not any(set(u)<set(v) for u in sets for v in sets))
            row=dict(answer=a,sources=sorted(sets))
            if a=='u':
                need(lines)
                flag,gap,condition=map(str.strip,lines.pop(0).split('|'))
                need(flag=='?'+str(j) and min(len(gap),len(condition))>=14)
                row.update(gap=gap,reopen=condition)
            group.append(row)
        result[tag]=group
    if lines:raise ValueError('extra responses')
    return result
if __name__=='__main__':
    r=parse(Path.cwd())
    print('packets',len(r),'tests',sum(map(len,r.values())))
