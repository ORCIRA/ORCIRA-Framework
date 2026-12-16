from portfolio14 import *
import boundary_check

def rows(cases):
    table={}
    for k,p in cases.items():
        active={s:r['text'] for s,r in p['sources'].items()}
        for i in range(3):
            for j,q in enumerate(p['claims']):
                table[k,i,j]=(q['key'][i]['answer'],'\n'.join([p['org']+' '+p['day']+' '+p['interval']+' UTC',q['text'],
                                *[s+' '+t for s,t in active.items()]]))
            if i<2:
                u=p['updates'][i]
                del active[u['withdraws']]
                active[u['id']]=u['text']
    return table

def sample(table):
    remaining={k for k,v in table.items() if v[0]!='u'}
    selected={}
    for tag in sorted(set(table)-remaining,key=lambda k:rank('unknown',k)):
        pick=min(remaining,key=lambda k:(k[:2]!=tag[:2],k[0]!=tag[0],k[1]!=tag[1],rank('match',k,tag)))
        selected[tag]=pick
        remaining.remove(pick)
    return selected

def send(root,lane,values,doc,issue):
    ids={rank('boundary',lane,k)[:12]:k for k in sorted(values,key=lambda k:rank(lane,'order',k))}
    body='\n\n'.join('## '+i+'\n'+values[k] for i,k in ids.items())+'\n'
    put(root,lane,'tasks.txt',body,issue)
    put(root,lane,doc,(HERE/doc).read_bytes(),issue)
    put(root,lane,'check.py',(HERE/'boundary_check.py').read_bytes(),issue)
    return ids

def start(root,issue=False):
    cases=ref.resolve(root)[0]
    table=rows(cases)
    matching=sample(table)
    values={k:table[k][1] for k in [*matching,*matching.values()]}
    panels={n:send(root,n,values,'LIMIT.md',issue) for n in ('N1','N2')}
    return table,matching,panels

def collect(root,panels,name,issue):
    results={};pins={}
    for lane,ids in panels.items():
        items=boundary_check.parse(root/lane)
        need(items.keys()==ids.keys(),'incomplete assignment')
        results[lane]={ids[t]:r for t,r in items.items()}
        pins[lane]=digest((root/lane/'answers.txt').read_bytes())
    store(root/(name+'.json'),encoded(pins),issue)
    return results

def review(root,issue=False):
    table,pairs,panels=start(root)
    proposed=collect(root,panels,'boundary-readers',issue)
    assignments={};orders={}
    for lane in ['N3','N4']:
        values={}
        for k in pairs:
            order=sorted(proposed,key=lambda a:rank('option',a,k,lane))
            orders[lane,k]=order
            values[k]=table[k][1]+'\n'+'\n'.join(str(i)+'. '+(' / '.join(proposed[n][k][1:]) if proposed[n][k][0]=='u' else '-') for i,n in enumerate(order,1))
        assignments[lane]=send(root,lane,values,'VERIFY.md',issue)
    return table,pairs,proposed,orders,assignments

if __name__=='__main__':
    os.umask(0o077)
    print([len(m) for m in {'first':start,'second':review}[sys.argv[1]](Path(sys.argv[2]),True)[-1].values()])
