from intake import *
from lineage import frame
from relationship_reader import parse_decisions
from collections import defaultdict
from check import need

def questions(sealed):
    rows,pins,pairs=frame(sealed)
    need(read(sealed/'legacy-pins.json')==pins and read(sealed/'pairs.json')==pairs,'changed lineage')
    suspected=defaultdict(set)
    for packet in read(sealed/'lineage-lock.json').values():
        for key,v in packet['decisions'].items():
            if v['rating']=='clear':
                continue
            for other in v['related'] or ['-']:
                a,b=sorted([key,other],reverse=True)
                suspected[a,b].add(v['basis'])
    for row in pairs:
        if row['hold']:
            a,b=sorted((row['left'],row['right']),reverse=True)
            suspected[a,b].add('Mechanical duplicate or near-duplicate. Confirm using the scope and source material.')
    links=[]
    for i,(a,b) in enumerate(sorted(suspected,key=lambda key:commit(['relation',key])),1):
        links.append(dict(id=f'T{i:03}',a=a,b=b,issues=sorted(suspected[a,b],key=commit)))
    allow={j for edge in links for j in (edge['a'],edge['b']) if j!='-'}
    records={j:rows[j] for j in sorted(allow)}
    return links,records

def prepare(work,sealed):
    links,records=questions(sealed)
    d=work/'relations'
    d.mkdir(mode=0o700)
    for f in ['RELATION.md','relationship_reader.py','check.py']:
        shutil.copyfile(HERE/f,d/f)
    store(d/'evidence.json',records)
    store(d/'links.json',links)
    with (d/'pairs.txt').open('x') as f:
        for x in links:
            print(x['id'],x['a'],x['b'],file=f)
            for i in (x['a'],x['b']):
                if i!='-':
                    print(i,records[i]['summary'],file=f)
            print('Points to test',' / '.join(x['issues']),file=f)
    store(sealed/'relations-input.json',{v.name:digest(v) for v in sorted(d.iterdir())})
    print('links',len(links),'associated records',len(records))

def seal(work,sealed):
    d=work/'relations'
    links,records=questions(sealed)
    for f,h in read(sealed/'relations-input.json').items():
        need(digest(d/f)==h,'input drift')
    need(links==read(d/'links.json') and records==read(d/'evidence.json'),'wrong frame')
    results=parse_decisions(d/'relations.txt',links)
    store(sealed/'relationship-rulings.json',dict(results=results,receipt=digest(d/'relations.txt')))
    shutil.copyfile(d/'relations.txt',sealed/'relations.txt')

def combine(sealed):
    links,_=questions(sealed)
    archive=read(sealed/'relationship-rulings.json')
    need(archive['receipt']==digest(sealed/'relations.txt') and archive['results']==parse_decisions(sealed/'relations.txt',links),'lineage ruling changed')
    return [(x['a'],x['b'],y['rating']) for x,y in zip(links,archive['results'])]

def groups(ids,links):
    neighbors=defaultdict(set)
    holds=set()
    for a,b,relation in links:
        if relation=='distinct':
            continue
        if relation=='unresolved':
            holds.update((a,b))
        if b!='-':
            neighbors[a].add(b)
            neighbors[b].add(a)
    done=set()
    clusters=[]
    for k in sorted(ids):
        if k in done:
            continue
        found={k}
        stack=[k]
        while stack:
            item=stack.pop()
            stack.extend(neighbors[item]-found)
            found.update(neighbors[item])
        done.update(found)
        reason=('unresolved' if found & holds else 'earlier' if found-set(ids) else 'linked' if len(found)>1 else 'unique')
        clusters.append(dict(members=sorted(found&set(ids)),reason=reason))
    return clusters

if __name__=='__main__':
    os.umask(0o077)
    {'prepare':prepare,'seal':seal}[sys.argv[1]](*map(Path,sys.argv[2:]))
