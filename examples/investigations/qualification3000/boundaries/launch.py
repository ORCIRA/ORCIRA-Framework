from commission import *
from scope_stage import freeze,contest
from integrity import close
import identity
from registry import normalize

def names(root,first,h4,s5,s6,s7,s8,index,issue):
    a=alerts(root)
    prior=identity.collect(h4/'sources',index,first)
    require(commit(sorted(prior))==read(h4/'identity.json')['screen'],'historical name drift')
    for d in (h4,s5,s6,s7,s8):
        prior.update(normalize(v['org']) for v in read(d/'proposals.json').values())
    require(len(prior)==66185,'prior names')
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

def brief(root,issue):
    fixed,w=freeze(root)
    a=alerts(root)
    for letter in LETTERS:
        sheet={}
        for k,row in a.items():
            code=row.split('|')[1]
            if code.startswith(letter):sheet[code]=dict(row=row,issues=fixed[k]['issues'])
        sheet=dict(sorted(sheet.items()))
        text='\n\n'.join(i+'\n'+'\n'.join(str(j)+' '+v for j,v in enumerate(row['issues'],1)) for i,row in sheet.items())+'\n'
        send(root/letter,{'fixed.txt':text,**{f:(STUDY/f).read_text() for f in ('DRAFT.md','draft.py')}},issue)
        lock(root/letter/'fixed.json',sheet,issue)
    return {r.split('|')[1]:k for k,r in a.items()}

def release(root):
    before(root)
    require(all(not (root/k/'records.txt').exists() for k in LETTERS),'exhibits already present')
    print('nominations',close(root,'PQW',True))
    a,w=freeze(root,True)
    brief(root,True)
    print('scope',sum(len(v['issues']) for v in a.values()),commit(a))

if __name__=='__main__':
    os.umask(0o077)
    fun={'launch':launch,'nominate':lambda d:propose(d,True),'challenge':lambda d:contest(d,True),'release':release}
    fun[sys.argv[1]](*map(Path,sys.argv[2:]))
