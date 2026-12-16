from wave import *
EXPECTED='68352a1add5f46a850ec88ff1d35f9cd1fcd41c0e5e03e3d44550229181d4dfd'

def capture(root,issue=False):
    p=read(root/'plan-lock.json')
    require(commit(p)==EXPECTED,'wrong pre-evidence commitment')
    d=root/'Q4'
    other=d/'later'
    if issue:
        other.mkdir(mode=0o700)
        shutil.copyfile(d/'alerts.txt',other/'alerts.txt')
        (d/'plans.txt').rename(other/'plans.txt')
        ids=[s.split(' | ')[0] for s in (d/'alerts.txt').read_text().splitlines()]
        with (d/'plans.txt').open('x') as f:
            for k in ids:
                f.write('|'.join([k,*p['Q'][k]])+'\n')
    before=plans(d)
    after=plans(other)
    require(list(before)==list(after) and (d/'alerts.txt').read_bytes()==(other/'alerts.txt').read_bytes(),'scope drift')
    delta={k:[j for j,(a,b) in enumerate(zip(before[k],after[k]),1) if a!=b] for k in before}
    require(all(len(before[k])==len(after[k]) for k in before),'question count drift')
    changed={k:v for k,v in delta.items() if v}
    require(len(changed)==sum(map(len,changed.values()))==3,'unregistered edits')
    receipt=dict(earlier=EXPECTED,projection=commit(before),later=commit(after),delta=changed,
                 raw=digest(other/'plans.txt'),reconstituted=digest(d/'plans.txt'))
    lock(root/'exception.json',receipt,issue)
    require(evidence(root)==p,'replay conflict')
    return set(changed)
if __name__=='__main__':
    os.umask(0o077)
    print('preserved alternate responses',len(capture(Path(sys.argv[2]),sys.argv[1]=='capture')))
