from wave import *
import identity
from registry import normalize
from intake import audit_input

def names(root,h4,idx,first,issue):
    a=alerts(root)
    prior=identity.collect(h4/'sources',idx,first)
    require(commit(sorted(prior))==read(h4/'identity.json')['screen'],'registry name drift')
    prior.update(normalize(p['org']) for p in read(h4/'proposals.json').values())
    spell={k:normalize(row.split('|')[2]) for k,row in a.items()}
    counts=Counter(spell.values())
    held=sorted(k for k,n in spell.items() if not n or n in prior or counts[n]!=1)
    result=dict(checked=len(spell),prior=len(prior),index=commit(sorted(prior)),conflicts=held)
    lock(root/'names.json',result,issue)
    print('prior names',len(prior),'checked',len(spell),'matches',len(held))

if __name__=='__main__':
    os.umask(0o077)
    names(*map(Path,sys.argv[2:]),sys.argv[1]=='issue')
