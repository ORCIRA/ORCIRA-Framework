"""Short blinded overlap screen. Preserve a hold if lineage cannot be distinguished."""
from pilot import records,save,pin,need,f

def screen(root,rows):
    origin=root/'Origin'
    old=set(line.split(' | ')[0] for line in (origin/'prior.txt').read_text().splitlines())
    new={pin(p)[:9]:n for n,p in rows.items()}
    raw=(origin/'screen.txt').read_bytes()
    marked={};held=set()
    for row in raw.decode().splitlines():
        tag,label,other,why=row.split('|')
        need(tag in new and tag not in marked and label in ('distinct','repeat','unclear'),'label')
        need(8<=len(why)<=500,'reason')
        if label=='distinct':need(other=='-','no match')
        else:
            need(other in old|set(new) and tag!=other,'nearest event')
            held.add(new[tag])
            if other in new:held.add(new[other])
        marked[tag]=label
    need(set(marked)==set(new),'five screened')
    save(root/'locked/origin.json',f.digest(raw))
    return held,f.Counter(marked.values())
