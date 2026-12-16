"""Issue disjoint, single-position counterexample probes."""
from pathlib import Path
import sys,os
BASE17=Path(__file__).resolve().parent
PRIOR=BASE17.parent/'reconciliation'
sys.path.insert(0,str(PRIOR))
from core16 import *
from cross16 import current
import probe_check

def cohort(prev,prior,args):
    first=keys(prior,args)
    bank=current(prev/'updated.json')
    need(bank['protected_assignments']==commit(first) and len(first)==100,'opening')
    need(bank['reserve']==commit(read(prev/'provisional.json')),'reserve')
    return first

def selected(prev,first):
    reference=read(prev/'references.json')
    need(commit(reference)==read(PRIOR/'data/reference.json')['ledger'],'reference changed')
    misses={tuple(v['key']) for v in reference if not v['primary']}
    flagged={tuple(v['key']):v['reason'] for v in reference if v['reason']!='matched'}
    t=truth(first)
    blocked={k for k,i,j in flagged}
    pool={z for z in t if z[0] not in blocked and z not in misses}
    def features(z):
        return t[z]['answer'],z[1],min(map(len,t[z]['sources'])),first[z[0]]['code'][0]
    pairs={};counts=Counter()
    for key in sorted(flagged,key=lambda z:(t[z]['answer']!='u',rank('pairs17',z))):
        def distance(v):return tuple(a!=b for a,b in zip(features(v),features(key)))
        other=min(pool,key=lambda v:(distance(v),rank('neighbor17',key,v)))
        pairs[key]=other
        for name,diff in zip(['answer','phase','size','author'],distance(other)):counts[name]+=not diff
        pool={z for z in pool if z[0]!=other[0]}
    need(len(blocked)==33 and len(pairs)==len(set(v[0] for v in pairs.values()))==62,'selection')
    return flagged,pairs,counts

def distribute(pairs,group):
    cases=defaultdict(list)
    for z in sorted(pairs.keys()|set(pairs.values())):cases[z[0]].append(z)
    slot={group+str(i):[] for i in range(1,6)}
    for k in sorted(cases,key=lambda x:(-len(cases[x]),rank('case17',group,x))):
        rooms=sorted(slot,key=lambda l:(len(slot[l]),rank('slot17',l,k)))
        need(len(cases[k])<=len(rooms),'reader exposure')
        for z,lane in zip(sorted(cases[k],key=lambda x:rank(group,'phase17',x)),rooms):
            slot[lane].append(z)
    return slot

def display(first,pairs,group):
    for lane,rows in distribute(pairs,group).items():
        view={}
        for z in sorted(rows,key=lambda v:rank('test17',lane,v)):
            k,i,j=z
            p=first[k]
            name=rank('token17',lane,z)[:12]
            m=alias('17'+lane,k,i,p)
            body=heading(p,i,name,m)+'\nTest / '+p['claims'][j]['text']
            view[name]=(z,m,body)
        need(len(view)==len(rows)==len({z[0] for z in rows}),'duplicate case')
        yield lane,view

def issue_folder(root,lane,doc,check,lines,sizes,issue):
    for name,content in [(doc,(BASE17/doc).read_bytes()),('check.py',(BASE17/check).read_bytes()),
            ('evidence.txt','\n\n'.join(lines)+'\n'),('sizes.json',encoded(sizes))]:
        put(root,lane,name,content,issue)

def probes(root,prev,first,issue=False):
    _,pairs,_=selected(prev,first)
    rooms={}
    for group in 'AB':
        for lane,view in display(first,pairs,group):
            issue_folder(root,lane,'READER.md','probe_check.py',[x[2] for x in view.values()],
                [(tag,list(m)) for tag,(z,m,_) in view.items()],issue)
            rooms[lane]=view
    return rooms

def capture_probes(root,prev,first,issue=False):
    groups={'A':{},'B':{}}
    pins={}
    for lane,view in probes(root,prev,first).items():
        rows=probe_check.parse(root/lane)
        need(list(view)==list(rows),'missing response')
        group=groups[lane[0]]
        for tag,(z,m,_) in view.items():
            row=rows[tag]
            need(z not in group,'duplicate')
            s=row['sources']
            group[z]=dict(row,sources=remap(s,m) if s!='-' else s)
        pins[lane]=digest((root/lane/'answers.txt').read_bytes())
    a,b=groups.values()
    need(len(a)==124 and a.keys()==b.keys(),'probe panel')
    store(root/'probes.json',encoded(pins),issue)
    return a,b

if __name__=='__main__':
    os.umask(0o077)
    root,prev,prior,*args=map(Path,sys.argv[1:])
    first=cohort(prev,prior,args)
    print(selected(prev,first)[2],{n:len(v) for n,v in probes(root,prev,first,True).items()})
