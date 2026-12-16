from commission import *
from dossiers import issue_inputs,freeze,contest
from integrity import close
import identity
from registry import normalize

def mix(letter):
    ids=sorted([letter+str(i+1).zfill(2) for i in range(10)],key=lambda i:commit(['08-mix',i]))
    return dict(sorted(zip(ids,[0]*3+[1]*3+[2]*4)))

def names(root,first,h4,s5,s6,s7,index,issue):
    a=alerts(root)
    prior=identity.collect(h4/'sources',index,first)
    require(commit(sorted(prior))==read(h4/'identity.json')['screen'],'historical name drift')
    for d in (h4,s5,s6,s7):
        prior.update(normalize(v['org']) for v in read(d/'proposals.json').values())
    require(len(prior)==66085,'prior names')
    n={k:normalize(v.split('|')[2]) for k,v in a.items()}
    freq=Counter(n.values())
    held=sorted(k for k,v in n.items() if not v or v in prior or freq[v]!=1)
    lock(root/'names.json',dict(history=commit(sorted(prior)),count=len(prior),checked=len(n),held=held),issue)
    print('names',len(n),len(prior),'held',len(held))

def launch(root,*archives):
    commission(root,False)
    a=plan_materials(root,True)
    print('alerts',len(a),commit(a))
    names(root,*archives,True)

def instructions(root,issue):
    for code in LETTERS:
        schedule=''.join(k+' '+str(x)+'\n' for k,x in mix(code).items())
        send(root/code,{'MIX.md':(STUDY/'MIX.md').read_text(),'mix.txt':schedule},issue)

def release(root):
    before(root)
    print('nominations',close(root,'PQW',True))
    a,w=freeze(root,True)
    issue_inputs(root,True)
    instructions(root,True)
    print('scope',sum(len(v['issues']) for v in a.values()),commit(a))

if __name__=='__main__':
    os.umask(0o077)
    fun={'launch':launch,'nominate':lambda d:propose(d,True),'challenge':lambda d:contest(d,True),'release':release}
    fun[sys.argv[1]](*map(Path,sys.argv[2:]))
