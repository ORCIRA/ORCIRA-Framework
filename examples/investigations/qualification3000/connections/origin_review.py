"""Reuse the existing inventory and blinded source controls, preserving both sides of a match."""
from run import *
from origin import screen
from pairs import identity,reserve_check,register,rubric,checks
from design import issue

def prepare(root,prior,soc,seal,previous,stage):
    issue(root)
    rows=setup(root)
    first=load(seal/'stage-100.canonical.json')
    bank=load(prior/'packets.json')
    past={i:first['packets'][v['position']] for i,v in enumerate(first['register'],1)}
    past.update({100+i:bank[f'T{i:03}'] for i in range(1,121)})
    past.update(enumerate(load(soc/'packets.json'),221))
    old=load(soc/'exclude-from-final.json')
    need(set(old['development'])==set(map(pin,past.values())) and not old['reserved'],'past')
    allrows=past|rows
    aliases={pin(p)[:9]:i for i,p in allrows.items()}
    need(len(aliases)==250,'alias')
    exclusion=dict(provider=old['provider'],reserved=[],prior=pin(old),development=list(map(pin,allrows.values())),material=f.SEAL)
    save(root/'exclude-from-final.json',exclusion)
    panel={n:identity(p,old['provider'][0]) for n,p in allrows.items()}
    for n in rows:panel[n]['family']=pin(['in-memory',rows[n]['code'][0]])
    reserve_check(panel.values(),[])
    historical=load(previous/'updated.json')
    used={k:set(v) for k,v in historical['used'].items()}
    protected={k:set() for k in used}
    for entry in historical['snapshots'].values():
        if entry['status']=='standing':
            for k,values in entry['keys'].items():protected[k].update(values)
    exact={}
    for n,row in sorted(allrows.items()):
        if n<=100:continue
        for k,vals in register.aliases(row).items():
            if n in rows:
                need(not protected[k].intersection(vals),'reserved collision')
                if set(vals)&used[k]:exact.setdefault(n,[]).append(k)
            used[k].update(vals)
    save(root/'fingerprints.json',dict(prior=pin(historical),exact=exact,cases={n:panel[n] for n in rows}))
    for subset,pack in [('new',rows),('prior',past)]:
        lines=sorted(' | '.join([pin(p)[:9],p['mechanism'],p['alert']]) for p in pack.values())
        save(root/'Origin'/(subset+'.txt'),('\n'.join(lines)+'\n').encode())
    if stage=='prepare':
        for b in BLOCKS:reference.generate(root,b,'alert')
        print(len(rows),'records',sum(len(p['claims']) for p in rows.values()),'objectives',len(exact),'fingerprint hits')
        return
    flagged,counts=screen(root,rows)
    matches=set()
    for line in (root/'Origin/screen.txt').read_text().splitlines():
        tag,label,other,_=line.split('|')
        if label!='distinct':matches.add(tuple(sorted((aliases[tag],aliases[other]))))
    links={};pages=[]
    if matches:
        controls=sorted(set(rows)-flagged,key=lambda n:pin(rows[n]))[:2]
        need(len(controls)==2,'control population')
        for a,b in sorted(list(matches)+[(n,n) for n in controls],key=lambda p:pin(['source',p])):
            def exhibit(n):
                p=allrows[n]
                header=' / '.join(p[k] for k in ('org','day','interval','alert'))
                return header,[e['text'] for e in p['sources'].values()]+[u['text'] for u in p['updates']]
            x,v=exhibit(a)
            y,w=exhibit(b)
            if a==b:v,w=v[::2],w[1::2]
            tag=pin(['blind pair',a,b])[:8]
            links[tag]=[a,b]
            one,two=sorted(['\n'.join([x]+v),'\n'.join([y]+w)],key=pin)
            pages.append('Pair '+tag+'\nOne / '+one+'\nTwo / '+two)
        folder=root/'Pairs'
        save(folder/'LINKAGE.md',(rubric/'LINKAGE.md').read_bytes())
        save(folder/'check.py',(rubric/'link_check.py').read_bytes())
        save(folder/'evidence.txt','\n\n'.join(pages).encode())
        save(folder/'sizes.json',list(links))
    save(root/'pairs.json',links)
    print('screen',counts,'material',len(matches),'export',len(links))
    if stage=='issue' and matches:return
    labels=checks.parse(folder) if matches else {}
    passed=all(labels[k].startswith('ss') for k,(a,b) in links.items() if a==b)
    held=set(exact)
    for k,(a,b) in links.items():
        if a!=b and (not passed or labels[k]!='ddd'):held.update([a,b])
    results=dict(held=sorted(held),screen=counts,exact=len(exact),controls=len(links)-len(matches),passed=passed,
       votes=Counter(labels[k] for k,(a,b) in links.items() if a!=b),receipt=f.digest((folder/'decisions.txt').read_bytes()) if matches else None)
    save(root/'lineage.json',results)
    print(results)
if __name__=='__main__':prepare(*map(Path,sys.argv[1:6]),sys.argv[6])
