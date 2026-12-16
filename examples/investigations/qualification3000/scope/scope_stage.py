"""Pre-evidence panels. Planner W is never an input to either scope decision."""
from batch import *
from scope_check import proposals
from challenge import challenges

def contest(root,issue=False):
    a,noms=propose(root)
    if issue: before(root)
    s={}
    for lane,ids in roster(a,'S'):
        x=proposals(root/lane)
        require(list(x)==ids,'proposer order')
        s.update(x)
    lock(root/'scope-base.json',s,issue)
    for lane,ids in roster(a,'T'):
        text=[]
        for k in ids:
            lines,_=proposal_view(a,noms,k)
            lines.extend(f'Issue {j} {q}' for j,q in enumerate(s[k]['claims'],1))
            text.append('\n'.join(lines))
        send(root/lane,{'prompts.txt':'\n\n'.join(text)+'\n',**{n:(BASE/n).read_text() for n in ['challenge.py','scope_check.py','CHALLENGE.md']}},issue)
        lock(root/lane/'base.json',{k:s[k]['claims'] for k in ids},issue)
    return s

def freeze(root,issue=False):
    base=contest(root)
    independent=collect(root,'W',issue)['W']
    fixed={}
    for lane,ids in roster(base,'T'):
        r=challenges(root/lane)
        require(list(r)==ids,'challenge order')
        for k,v in r.items():
            fixed[k]=dict(issues=base[k]['claims']+v['add'],review=v)
    lock(root/'scope-final.json',fixed,issue)
    return fixed,independent

if __name__=='__main__':
    os.umask(0o077)
    r={'challenge':contest,'freeze':freeze}[sys.argv[1]](Path(sys.argv[2]),True)
    print('commitment',commit(r))
