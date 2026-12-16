"""Check prior fingerprints without opening protected records. Only disputed templates go to review."""
from pilot import *
from origin import screen
from origins import identity,reserve_check
from resolve import checks,rubric
sys.path.insert(0,str(HERE.parent/'separation'))
import register
from collections import Counter,defaultdict

def inspect(root,prior,seal,previous,collect=False):
    rows=setup(root)
    first=load(seal/'stage-100.canonical.json')
    bank=load(prior/'packets.json')
    screen(root,rows)
    allrows={i:first['packets'][v['position']] for i,v in enumerate(first['register'],1)}
    allrows.update({100+i:bank[f'T{i:03}'] for i in range(1,121)})
    allrows.update(rows)
    aliases={pin(p)[:9]:i for i,p in allrows.items()}
    excluded=load(root/'exclude-from-final.json')
    need(len(aliases)==len(set(excluded['development']))==225,'roster')
    panel={n:identity(p,excluded['provider'][0]) for n,p in allrows.items()}
    for n in rows:panel[n]['family']=pin(['soc-pilot','one'])
    reserve_check(panel.values(),[])
    old=load(previous/'updated.json')
    used={k:set(v) for k,v in old['used'].items()}
    for n,row in sorted(allrows.items()):
        if n<=100:continue
        for k,vals in register.aliases(row).items():
            if n in rows:need(not set(vals)&used[k],'historical alias '+k)
            used[k].update(vals)
    matches=[]
    for line in (root/'Origin/screen.txt').read_text().splitlines():
        tag,label,other,_=line.split('|')
        if label!='distinct':matches.append((aliases[tag],aliases[other]))
    controls=sorted(set(rows)-{a for a,b in matches},key=lambda n:pin(allrows[n]))[:2]
    pages=[];links={}
    for a,b in sorted(matches+[(n,n) for n in controls],key=lambda p:pin(['source',p])):
        def exhibit(n):
            p=allrows[n]
            header=' / '.join(p[k] for k in ['org','day','interval','alert'])
            return header,[e['text'] for e in p['sources'].values()]+[u['text'] for u in p['updates']]
        x,v=exhibit(a)
        y,w=exhibit(b)
        if a==b:v,w=v[::2],w[1::2]
        tag=pin(['pair',a,b])[:8]
        links[tag]=[a,b]
        one,two=sorted(['\n'.join([x]+v),'\n'.join([y]+w)],key=pin)
        pages.append('Pair '+tag+'\nOne / '+one+'\nTwo / '+two)
    folder=root/'Pairs'
    save(folder/'LINKAGE.md',(rubric/'LINKAGE.md').read_bytes())
    save(folder/'check.py',(rubric/'link_check.py').read_bytes())
    save(folder/'evidence.txt','\n\n'.join(pages).encode())
    save(folder/'sizes.json',list(links))
    save(root/'registration.json',dict(cases={n:panel[n] for n in rows},history=pin(old),prior=pin(bank),pairs=links))
    if not collect:return
    labels=checks.parse(folder)
    passed=all(labels[k].startswith('ss') for k,(a,b) in links.items() if a==b)
    held=set()
    for k,(a,b) in links.items():
        if a!=b and (not passed or labels[k]!='ddd'):held.update([a,b])
    results=dict(held=sorted(held),controls=len(controls),passed=passed,
       votes=Counter(labels[k] for k,(a,b) in links.items() if a!=b),receipt=f.digest((folder/'decisions.txt').read_bytes()))
    save(root/'lineage.json',results)
    print(results)
if __name__=='__main__':inspect(*map(Path,sys.argv[1:5]),len(sys.argv)>5)
