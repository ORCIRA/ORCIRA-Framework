"""Verify commitments and display isolated views of the frozen reference."""
import sys,os,math,random
from pathlib import Path
from collections import Counter,defaultdict
HERE=Path(__file__).resolve().parent
LAST=HERE.parent/'distinction'
sys.path.insert(0,str(LAST))
import final15 as f
from final15 import need,digest,read,encoded,put,store,commit,text_packet,rank
import reader_check

def keys(prev,args):
    prior=f.current(prev/'final.json')
    first=f.old.inventory(args)[0]
    need(commit(first)==prior['protected_assignments'],'opening commitment')
    need(len(first)==100 and len(prior['watch'])==45 and set(prior['watch'])<=set(first),'watch membership')
    need(len(prior['snapshots'])==909,'registered proposals')
    need(commit(read(prev/'provisional.json'))==prior['reserve'],'provisional commitment')
    need(all(prior['snapshots'][commit(text_packet(v))]['status']=='opening' for v in first.values()),'opening drift')
    return first

def truth(first):
    return {(k,i,j):q['key'][i] for k,p in first.items() for j,q in enumerate(p['claims']) for i in range(3)}

def live(p,i):
    need(i in (0,1,2),'invalid phase')
    active={s:v['label']+' / '+v['text'] for s,v in p['sources'].items()}
    for u in p['updates'][:i]:
        del active[u['withdraws']]
        active[u['id']]=u['text']
    return active

def alias(lane,k,i,p):
    active=live(p,i)
    order=sorted(active,key=lambda s:rank('exhibit',lane,k,i,s))
    return dict(zip('ABCDEFG'[:len(order)],order,strict=True))

def heading(p,i,code,mapping):
    records=live(p,i)
    return '\n'.join(['## '+code,p['org']+' / '+p['day']+' / '+p['interval']+' UTC',
                      *[t+' '+records[v] for t,v in mapping.items()]])

def allocation(first,group,n=8):
    order=sorted(first,key=lambda k:rank('accounts',group,k))
    chunks=defaultdict(list)
    for j,k in enumerate(order):
        phases=sorted(range(3),key=lambda i:rank('phases',group,k,i))
        for step,i in enumerate(phases):
            chunks[group+str(1+(3*j+step)%n)].append((k,i))
    need(all(len(rows)==len({k for k,i in rows}) for rows in chunks.values()),'exposure across versions')
    return chunks

def readers(root,first,issue=False):
    views={}
    for group in 'AB':
        for lane,chunk in allocation(first,group).items():
            links={};sizes=[];lines=[]
            for k,i in sorted(chunk,key=lambda t:rank('packet',lane,t)):
                p=first[k]
                code=rank('blind',lane,k,i)[:12]
                mapping=alias(lane,k,i,p)
                order=sorted(range(len(p['claims'])),key=lambda j:rank('test',lane,k,i,j))
                links[code]=k,i,mapping,order
                sizes.append([code,len(order),list(mapping)])
                lines.append('\n'.join([heading(p,i,code,mapping),*[str(n)+'. '+p['claims'][j]['text'] for n,j in enumerate(order,1)]]))
            need(len(links)==len(chunk),'packet collision')
            for name,content in [('READER.md',(HERE/'READER.md').read_bytes()),('check.py',(HERE/'reader_check.py').read_bytes()),
                   ('sizes.json',encoded(sizes)),('evidence.txt','\n\n'.join(lines)+'\n')]:
                put(root,lane,name,content,issue)
            views[lane]=links
    return views

def remap(combo,mapping):
    return ''.join(sorted(mapping[t] for t in combo))

def capture(root,first,issue=False):
    views=readers(root,first)
    a={};b={};pins={}
    for lane,links in views.items():
        target=a if lane.startswith('A') else b
        responses=reader_check.parse(root/lane)
        need(list(links)==list(responses),'missing records')
        pins[lane]=digest((root/lane/'answers.txt').read_bytes())
        for code,(k,i,mapping,order) in links.items():
            for j,row in zip(order,responses[code],strict=True):
                need((k,i,j) not in target,'duplicate')
                target[k,i,j]=dict(row,sources=sorted(remap(z,mapping) for z in row['sources']))
    need(a.keys()==b.keys()==truth(first).keys() and len(a)==1377,'coverage')
    store(root/'readers.json',encoded(pins),issue)
    return a,b

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[1:])
    first=keys(prev,args)
    print(len(first),len(truth(first)),[len(v) for v in readers(root,first,True).values()])
