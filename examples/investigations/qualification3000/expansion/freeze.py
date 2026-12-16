"""Import original intake with unchanged order, prevent provider crossover."""
from pathlib import Path
import os,sys
from field import SEAL,save,need,pin,digest,load,HERE,records,allocation
sys.path.insert(0,str(HERE.parent/'premises'))
from supply17 import cases
def freeze(root,intake,original):
    os.umask(0o077)
    for file,sha in [('authors.json','27a1ada31bd8e5aae583e5059ab6334b464cf3f042c88eccb93dd4071758449f'),
                     ('similarity.json','6b03023dfc77fcd2934e3df0f9c58ee5469773305d476923ba11413cfff3a5f3')]:
        need(digest((intake/file).read_bytes())==sha,'intake drift')
    c=cases(intake)
    need(pin(c)==SEAL,'incoming records')
    save(root/'packets.json',c)
    prior=original/'stage-100.canonical.json'
    need(digest(prior.read_bytes())=='459f15907c2e13d476b5e4b45b276e22ee12c5fe3001d535f518adbfb76e71eb','prior')
    providers={s['provider'] for s in load(prior)['register']}
    need(len(providers)==1,'shared provider')
    rows=records(root)
    deny=dict(provider=sorted(providers),material=SEAL,development=[pin(v) for v in rows.values()],reserved=[])
    save(root/'exclude-from-final.json',deny)
    save(root/'assignments.json',allocation(rows))
    for i in ('I1','I2','I3'):
        for name in ('LINK.md','check_links.py','index.txt','new.txt','records.json'):
            save(root/i/name,(intake/i/name).read_bytes())
    print(len(rows),'development cases')
if __name__=='__main__':freeze(*map(Path,sys.argv[1:]))
