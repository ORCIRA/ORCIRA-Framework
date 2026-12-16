from commission import *
from dossiers import mapper_inputs,issue_inputs,freeze,contest
from integrity import close
import identity
from registry import normalize

def names(root,first,h4,s5,s6,index,issue):
    a=alerts(root)
    prior=identity.collect(h4/'sources',index,first)
    require(commit(sorted(prior))==read(h4/'identity.json')['screen'],'changed historical records')
    for d in (h4,s5,s6):
        prior.update(normalize(v['org']) for v in read(d/'proposals.json').values())
    require(len(prior)==65985,'prior name divergence')
    n={k:normalize(v.split('|')[2]) for k,v in a.items()}
    freq=Counter(n.values())
    held=sorted(k for k,v in n.items() if not v or v in prior or freq[v]!=1)
    result=dict(history=commit(sorted(prior)),count=len(prior),checked=len(n),held=held)
    lock(root/'names.json',result,issue)
    print('names',len(n),len(prior),'held',len(held))

def launch(root,*archives):
    commission(root,False)
    a=plan_materials(root,True)
    print('alerts',len(a),commit(a))
    names(root,*archives,True)

def release(root):
    before(root)
    print('nominations',close(root,'PQW',True))
    a,w=freeze(root,True)
    mapper_inputs(root,True)
    issue_inputs(root,True)
    for letter in LETTERS:send(root/letter,{'LATER.md':(STUDY/'LATER.md').read_text()},True)
    print('frozen',sum(len(v['issues']) for v in a.values()),commit(a))

if __name__=='__main__':
    os.umask(0o077)
    fun={'launch':launch,'nominate':lambda d: propose(d,True),'challenge':lambda d:contest(d,True),'release':release}
    fun[sys.argv[1]](*map(Path,sys.argv[2:]))
