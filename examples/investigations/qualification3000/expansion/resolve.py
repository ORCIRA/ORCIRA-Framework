"""Recheck only consequential uncertain lineage. Keep preliminary final candidates aside."""
from field import *
rubric=HERE.parent/'premises'
checks=module('pairs',rubric/'link_check.py')
def pairs(root,u,s,collect=False):
    ledger=load(root/'origin-ledger.json')
    v=load(u/'similarity.json')
    bank=load(s/'updated.json')
    need(pin(bank)==v['history'],'lineage')
    sample={f'T{n-100:03}' for n in records(root)}
    old={k for k,w in v['aliases'].items() if bank['snapshots'][w]['status']=='opening'}
    active=sample|old
    needed=[pair for pair in ledger['links'] if set(pair)&active]
    need(len(needed)==11,'material origin decisions')
    view=load(root/'I1/records.json')
    for a,b in needed:
        for tag in (a,b):
            if tag in v['aliases']:
                need(bank['snapshots'][v['aliases'][tag]]['status']!='standing','provisional')
    controls=sorted(sample-set(ledger['flags']),key=lambda k:pin(['duplicate',k]))[:2]
    panel=sorted(needed+[[c,c] for c in controls],key=lambda p:pin(['review',p]))
    link={};pages=[]
    for p in panel:
        key=pin(['dispute',p])[:8]
        link[key]=p
        a,b=sorted(p,key=lambda t:pin(['order',t]))
        x,y=view[a],view[b]
        if a==b:
            lines=x.splitlines()
            x='\n'.join([lines[0]]+lines[1::2])
            y='\n'.join([lines[0]]+lines[2::2])
        pages.append('Pair '+key+'\nOne / '+x+'\nTwo / '+y)
    need(len(link)==len(panel),'pair assignment')
    folder=root/'Pairs'
    save(folder/'LINKAGE.md',(rubric/'LINKAGE.md').read_bytes())
    save(folder/'check.py',(rubric/'link_check.py').read_bytes())
    save(folder/'evidence.txt','\n\n'.join(pages).encode())
    save(folder/'sizes.json',list(link))
    if not collect:return
    labels=checks.parse(folder)
    passed=all(labels[tag][:2]=='ss' for tag,(a,b) in link.items() if a==b)
    held=set();counts=Counter()
    for tag,(a,b) in link.items():
        if a==b:continue
        counts[labels[tag]]+=1
        if not passed or labels[tag]!='ddd':held.update([a,b])
    held.update(k for k in sample if v['checks'][k] or v['related'][k])
    oldheld=held&old
    newheld={100+int(k[1:]) for k in held&sample}
    save(root/'arbitration.json',dict(links=link,ratings=labels,passed=passed,remaining=sorted(held),
            receipt=digest((folder/'decisions.txt').read_bytes())))
    return newheld,dict(ratings=counts,controls=len(controls),controls_passed=passed,held=len(newheld),original_flagged=len(oldheld))
if __name__=='__main__':
    os.umask(0o077)
    p=pairs(*map(Path,sys.argv[1:4]),len(sys.argv)>4)
    if p:print(p[1])
