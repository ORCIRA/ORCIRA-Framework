from author15 import *
from pairs15 import pairs,token
import close14 as old
from collections import Counter,defaultdict
from itertools import combinations,product
from intake14 import read,rank,commit,text_packet,register,split,received,check,controls,assign,material

def cases(root,issue=False):
    authors(root)
    ns={'__name__':'ten'}
    exec(compile(parser(),'ten.py','exec'),ns)
    items={};pins={}
    for c in 'ABCDEFGH':
        p=root/c/'cases.txt'
        rows=ns['parse'](p)
        need(all(v['code'].startswith(c) for v in rows),'wrong author')
        items.update({v['code']:v for v in rows})
        pins[c]=digest(p.read_bytes())
    need(len(items)==80,'incomplete batch')
    records={f'T{i:03}':items[k] for i,k in enumerate(sorted(items,key=lambda k:token('15',k)),1)}
    store(root/'authors.json',encoded(dict(files=pins,packets=commit(records))),issue)
    return records

def family(root,issue=False):
    batch=cases(root)
    controls_text=controls()[0]
    lanes={}
    for label in 'LMUV':
        full=label in 'UV'
        # The controls have only short descriptions, and no simulated evidence.
        values={**material(batch,full),**controls_text}
        n=4 if full else 2
        keys=sorted(values,key=lambda k:token('rating',label,k))
        for i in range(n):
            name=label+str(i+1)
            lanes[name]=assign(root,name,{k:values[k] for k in keys[i::n]},issue)
    return lanes

def join(rooms):
    reviews=defaultdict(dict)
    for n,v in rooms.items():
        need(not reviews[n[0]].keys()&v.keys(),'repeated rating')
        reviews[n[0]].update(v)
    return reviews

def verdict(rows):
    need(len(rows)==4,'panel')
    if old.outside(rows):return 'outside'
    if old.shared(rows[:2]) or old.shared(rows[2:]):return 'protected'
    return 'pending'

def classifications(root,issue=False):
    panels=join(received(root,family(root),check,'subjects',issue))
    batch=cases(root)
    truth=controls()[1]
    def votes(k):return [panels[n][k] for n in 'LMUV']
    calibration=Counter()
    for k,t in truth.items():
        v=votes(k)
        if t!='X':
            calibration['false_outside']+=old.outside(v[:2]) or old.outside(v[2:])
            calibration['caught']+=all(val!='X' and conf=='certain' for val,conf in v)
        else:calibration['specific']+=old.outside(v)
        calibration['exact']+=all(row==[t,'certain'] for row in v)
    results={k:verdict(votes(k)) for k in batch}
    details=Counter()
    for k in batch:
        v=votes(k)
        for n,rows in [('short',v[:2]),('full',v[2:])]:
            details[n+'_outside']+=old.outside(rows)
            details[n+'_shared']+=old.shared(rows)
            details[n+'_same']+=rows[0][0]==rows[1][0]
            details[n+'_multiple']+=sum(len(x)>1 for x,y in rows)
            details[n+'_uncertain']+=sum(y=='unsure' for x,y in rows)
        details['lost']+=old.outside(v[:2]) and not old.outside(v[2:])
        details['gained']+=old.outside(v[2:]) and not old.outside(v[:2])
    return results,dict(calibration=calibration,totals=Counter(results.values()),detail=details,
                        suspend=bool(calibration['false_outside']))

if __name__=='__main__':
    os.umask(0o077)
    root=Path(sys.argv[2])
    if sys.argv[1]=='prepare':
        print('proposals',len(cases(root,True)))
        print('panels',[len(v) for v in family(root,True).values()])
    if sys.argv[1]=='collect':print(classifications(root,True)[1])
