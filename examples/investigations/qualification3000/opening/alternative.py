"""Resolve the one shorter reference that was used in investigator reports."""
from trial import *
def project_alternative(root,collect=False):
    source=None
    for b in BLOCKS:
        p=records(root)
        _,keys=reference.generate(root,b,'collect')
        for (n,i,j),(a,refs,_) in keys.items():
            claim=p[n]['claims'][j]
            gold=claim['key'][i]
            if a!=gold['answer'] or any(set(s)<=set(refs) for s in gold['sources']):continue
            need(source is None and refs!='-','single disputed subset')
            source=n,i,j,a,refs
    n,i,j,a,refs=source
    packet=p[n];obs=active(packet,i)
    tag=pin(['scope',n,i,j])[:8]
    lines=['Packet / '+packet['day']+' '+packet['interval']+' UTC']
    lines.extend(k+' '+obs[k] for k in sorted(refs))
    lines.append(tag+' | '+packet['claims'][j]['text'])
    folder=root/'Short'
    save(folder/'KEY.md',reference.TASK.encode())
    save(folder/'check.py',(X/'key_check.py').read_bytes())
    save(folder/'exhibits.txt','\n'.join(lines).encode())
    save(folder/'sizes.json',[[tag,sorted(refs)]])
    if not collect:return
    verdict,cites,_=reference.key_check.parse(folder)[tag]
    receipt=digest((folder/'key.txt').read_bytes())
    save(root/'locked/alternative.json',receipt)
    return (n,i,j),dict(receipt=receipt,accepted=verdict==a,count=1)
if __name__=='__main__':
    os.umask(0o077)
    project_alternative(Path(sys.argv[1]))
