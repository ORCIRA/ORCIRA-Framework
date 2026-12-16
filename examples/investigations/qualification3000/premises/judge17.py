from review17 import *
import judge17_check

def previous(prev,first):
    a,b=capture(prev,first)
    timelines=read(prev/'histories.json')
    need(commit(timelines)==read(PRIOR/'data/context.json')['digest'],'history changed')
    h={tuple(v['key']):v['readings'] for v in timelines}
    return {k:{(v['answer'],s) for v in [row,a[k],b[k],*h.get(k,[])] for s in v['sources'] or ['-']}
            for k,row in truth(first).items()}

def candidate(row):return row['answer'],row['sources']

def panels(root,prev,first,issue=False):
    readings=capture_probes(root,prev,first)
    old=previous(prev,first)
    _,pairs,_=selected(prev,first)
    rooms={}
    for group in 'JK':
        for lane,view in display(first,pairs,group):
            sizes=[];pages=[];references={}
            for tag,(z,m,body) in view.items():
                labels={v:k for k,v in m.items()}
                rows=[reader[z] for reader in readings]
                options=sorted(old[z]|{candidate(x) for x in rows},key=lambda v:rank('option',lane,z,v))
                ordered=sorted(range(2),key=lambda n:rank('probe',lane,z,n))
                texts=[body];codes=[];indices=[]
                for i,(ans,s) in enumerate(options,1):
                    rep=remap(s,labels) if s!='-' else '-'
                    codes.append((ans,rep))
                    texts.append('Proof '+str(i)+' / '+ans+':'+rep)
                for i,n in enumerate(ordered,1):
                    v=rows[n];idx=options.index(candidate(v))
                    indices.append(idx)
                    texts.append('Reading '+str(i)+' for Proof '+str(idx+1)+' / Holds: '+v['yes']+
                        ' / Fails: '+v['no']+' / Basis: '+v['basis']+' / Reopen: '+v['more'])
                sizes.append([tag,codes,indices])
                pages.append('\n'.join(texts))
                references[tag]=(z,options,ordered)
            issue_folder(root,lane,'JUDGE.md','judge17_check.py',pages,sizes,issue)
            rooms[lane]=references
    return rooms

def collect(root,prev,first,issue=False):
    results={'J':{},'K':{}};pins={}
    for lane,view in panels(root,prev,first).items():
        grades=judge17_check.parse(root/lane)
        pins[lane]=digest((root/lane/'decisions.txt').read_bytes())
        need(list(grades)==list(view),'incomplete')
        target=results[lane[0]]
        for tag,(z,opts,order) in view.items():
            gr,votes,note=grades[tag]
            need(z not in target,'duplicate')
            target[z]=(dict(zip(opts,gr,strict=True)),{k for k,v in zip(order,votes) if v=='y'},note)
    a,b=results.values()
    need(a.keys()==b.keys() and len(a)==124,'scope')
    store(root/'judges.json',encoded(pins),issue)
    return a,b

if __name__=='__main__':
    os.umask(0o077)
    root,prev,prior,*args=map(Path,sys.argv[1:])
    print({k:len(v) for k,v in panels(root,prev,cohort(prev,prior,args),True).items()})
