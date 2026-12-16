"""Screen names against fixed historical material without exporting names or private IDs."""
from batch import *
import identity
from registry import normalize

def screen(root,first,prior,last,index,issue):
    a=alerts(root)
    prior_names=identity.collect(prior/'sources',index,first)
    require(commit(sorted(prior_names))==read(prior/'identity.json')['screen'],'changed screen')
    for wave in (prior,last):
        cases=read(wave/'proposals.json')
        require(commit(cases) in (read(wave/'proposal-lock.json')['proposed'],) if wave==prior else
                commit(cases)==read(wave/'author-lock.json')['proposals'],'historical proposals')
        prior_names.update(normalize(v['org']) for v in cases.values())
    names={k:normalize(row.split('|')[2]) for k,row in a.items()}
    freq=Counter(names.values())
    overlaps=sorted(k for k,v in names.items() if not v or v in prior_names or freq[v]!=1)
    record=dict(history=commit(sorted(prior_names)),count=len(prior_names),checked=len(names),held=overlaps)
    lock(root/'names.json',record,issue)
    print('compared',len(names),'names with',len(prior_names),'matches',len(overlaps))
if __name__=='__main__':
    os.umask(0o077)
    screen(*map(Path,sys.argv[2:]),sys.argv[1]=='issue')
