from resolve16 import *

def relation(a,b):
    if set(a)<set(b):return 'larger'
    if set(a)>set(b):return 'smaller'
    if set(a)==set(b):return 'same'
    return 'other'

def matches(first,submissions):
    (a,b),frozen,q,left,right=submissions
    sample={}
    for key in sorted(q):
        opts=left[key]&right[key]
        v=frozen[key]
        if not opts or any(x[0]==v['answer'] and x[1] in v['sources'] for x in opts):continue
        candidates=[(u,alt[1],alt[0]) for u in v['sources'] for alt in opts]
        small,large,ans=min(candidates,key=lambda z:(not set(z[0])<set(z[1]),len(z[1]),len(z[0]),z))
        sample[key]=(v['answer'],small,ans,large,'alternative')
    blocked={k for k,i,j in sample}
    choices={}
    for key,v in frozen.items():
        k,i,j=key
        if k in blocked or not same([v,a[key],b[key]]):continue
        if not (v['sources']==a[key]['sources']==b[key]['sources']):continue
        if key in q and not any(t[0]==v['answer'] and t[1] in v['sources'] for t in left[key]&right[key]):continue
        free=set(live(first[k],i))-set(''.join(v['sources']))
        if not free:continue
        source=min(v['sources'],key=lambda x:(len(x),x))
        add=min(free,key=lambda x:rank('control',key,x))
        choices[key]=(v['answer'],source,v['answer'],''.join(sorted(source+add)),'comparison')
    pairs={}
    used=set()
    for key in sorted(sample,key=lambda t:(sample[t][0]!='u',rank('pair',t))):
        k,i,j=key
        val,short,*_=sample[key]
        def weight(t):
            return (choices[t][0]!=val,t[1]!=i,len(choices[t][1])!=len(short),
                    first[t[0]]['code'][0]!=first[k]['code'][0],rank('neighbor',key,t))
        other=min((t for t in choices if t[0] not in used),key=weight)
        pairs[key]=other
        used.add(other[0])
    need(len(sample)==len(used)==51,'comparison size')
    return {**sample,**{k:choices[k] for k in pairs.values()}},pairs

def split_slots(units,group):
    assignments={group+str(j):[] for j in range(10)}
    for k in sorted({v[0] for v in units},key=lambda row:rank('row',group,row)):
        tasks=sorted([(key,n) for key in units if key[0]==k for n in (0,1)],key=lambda t:rank('cell',group,t))
        lanes=sorted(assignments,key=lambda n:(len(assignments[n]),rank('slot',group,k,n)))
        need(len(tasks)<=len(lanes),'exposure')
        for t,lane in zip(tasks,lanes):assignments[lane].append(t)
    return assignments

def assign_subset(root,first,issue=False):
    data=decisions(root,first)
    units,pairs=matches(first,data)
    rooms={}
    for group in 'EF':
        for lane,slots in split_slots(units,group).items():
            view={};lines=[];sizes=[]
            for key,n in sorted(slots,key=lambda t:rank('order',lane,t)):
                k,i,j=key
                p=first[k];source=units[key][1+2*n]
                tag=rank('test',key,lane,n)[:12]
                codes=sorted(source,key=lambda x:rank('mask',lane,key,x))
                m=dict(zip('ABCDEFG',codes))
                lines.append(heading(p,i,tag,m)+'\n1. '+p['claims'][j]['text'])
                sizes.append((tag,1,list(m)))
                view[tag]=key,n,m
            need(len(view)==len(slots),'tag collision')
            for name,value in [('READER.md',(HERE/'READER.md').read_bytes()),('check.py',(HERE/'reader_check.py').read_bytes()),
                ('evidence.txt','\n\n'.join(lines)+'\n'),('sizes.json',encoded(sizes))]:
                put(root,lane,name,value,issue)
            rooms[lane]=view
    return rooms,units,pairs

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[1:])
    out,units,pairs=assign_subset(root,keys(prev,args),True)
    print({k:len(v) for k,v in out.items()},'same verdict paired',sum(units[k][0]==units[t][0] for k,t in pairs.items()))
