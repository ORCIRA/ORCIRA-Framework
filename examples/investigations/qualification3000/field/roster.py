"""Protect identities across splits without requiring all 500 before the first attempt."""
from field import *

def reserve_check(registrations,reserved,final=False):
    used={};cases=set()
    for side,rows in [('trial',registrations),('reserve',reserved)]:
        for row in rows:
            for dim in ['event','organization','template','provider','family','exhibit_set']:
                value=row.get(dim)
                need(isinstance(value,str) and len(value)==64 and set(value)<=set('0123456789abcdef'),'missing '+dim)
                identity=(dim,value)
                need(used.setdefault(identity,side)==side,'split overlap '+dim)
                if dim in ('event','template','exhibit_set'):
                    need(identity not in cases,'repeated '+dim)
                    cases.add(identity)
    if final:need(len(reserved)==500,'final 500 must be frozen')
    need(len(reserved)<=500,'reserve size')
    return len(reserved)

def roster(seal,prev,early):
    records(seal)
    rows=load(seal/'stage-100.canonical.json')['register']
    reserve_check(rows,[])
    snapshots={}
    for path,expected in [(prev/'updated.json','057a99dab1ef48356cc58b50d2440f78fb49eaf4a245988eeec85788753c5a01'),
            (prev/'trace.json','a75802239bdf8c18fb2efeb44ee7f88a2b53a611e61aeb8231e916686d2789e6'),
            (prev/'references.json','f38a6e6b8ef1f6aed256912e7affcd13722bbe64df45f91e90bfd745602c033b'),
            (early/'assessments.json','79cdf2bfbdbe3fe8ffd6db1ae25f7b5eacf8b2454585c0518ba74526621a37dc')]:
        need(digest(path.read_bytes())==expected,'review archive')
        snapshots[path.stem]=load(path)
    trace=snapshots['trace']
    codes={v['event']:k for k,v in trace.items()}
    watch=set(snapshots['updated']['watch'])
    concerns={tuple(v['key']) for v in snapshots['references'] if not v['primary'] or v['reason']!='matched'}
    concerns.update(tuple(v['key']) for v in snapshots['assessments'] if v['action']!='affirm')
    index={}
    for n,row in enumerate(rows,1):
        k=codes[row['event']]
        need(row['origin']=='constructed' and row['rights_review'] and row['stage']==100,'source status')
        index[n]=dict(event=row['event'],registered=pin(row),source_review=k in watch,
                      disputed=sorted((i,j) for t,i,j in concerns if t==k))
    return index
if __name__=='__main__':
    os.umask(0o077)
    root,*archives=map(Path,sys.argv[1:])
    index=roster(*archives)
    save(root/'roster.json',index)
    print('sealed',len(index),'flagged',sum(bool(i['source_review'] or i['disputed']) for i in index.values()))
