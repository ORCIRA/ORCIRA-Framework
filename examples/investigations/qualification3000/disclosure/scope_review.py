"""Keep the full-catalog challenge separate from the first 16-question screen."""
from session import *
from collections import Counter,defaultdict
def audit(root):
    q=f.GRAPHS['15'].q
    dest=root/'ReviewScope'
    catalog='\n'.join(k+' | '+v['prompt']+' | '+str(v['metadata'].get('usage','')) for k,v in q.items())
    selected={r.split('|')[0].strip() for r in (root/'Meaning/view.txt').read_text().splitlines()}
    tests=[row for row in (root/'Meaning/tests.txt').read_text().splitlines() if row.split('|')[0].strip() in selected]
    assert len(tests)==41 and len(q)==533
    save(dest/'all.txt',catalog.encode());save(dest/'claims.txt',('\n'.join(tests)+'\n').encode())
    lookup=load(root/'view-index.json')
    lines=(dest/'decisions.txt').read_text().splitlines()
    counts=Counter();role=defaultdict(Counter);events=defaultdict(set);seen=set()
    for line in lines:
        tag,mark,near,note=map(str.strip,line.split('|'))
        assert tag in selected and tag not in seen and note and mark in ('partial','gap','fit','ambiguous','outside')
        assert near=='-' or all(k.strip() in q for k in near.split(','))
        seen.add(tag);n,a,j,chosen=lookup[tag]
        counts[mark]+=1;role[a][mark]+=1
        events[mark].add(n);events[a+'_'+mark].add(n)
        if mark in ('partial','gap'):events['gap_or_partial'].add(n)
    assert seen==selected
    result=dict(catalog=len(q),counts=counts,per_arm=role,events={k:len(v)for k,v in events.items()},receipt=pin(lines))
    print(result)
    save(HERE/'data/full-catalog.json',result)
if __name__=='__main__':audit(Path(sys.argv[1]))
