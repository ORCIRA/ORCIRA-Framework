"""Open only the next scheduled portion of the previous sealed corpus."""
from pathlib import Path
import sys,os
HERE=Path(__file__).resolve().parent
X=HERE.parent/'expansion'
sys.path.insert(0,str(X))
import field as f
from field import need,load,pin,save,digest,active,Counter,defaultdict
BLOCKS=range(26,31)
def records(root):
    data=load(root/'packets.json')
    need(f.pin(data)==f.SEAL and len(data)==120,'intake commitment')
    return {n:data[f'T{n-100:03}'] for n in range(126,151)}
f.BLOCKS=BLOCKS
f.records=records
import reference
def prep(root,prior,phase):
    os.umask(0o077)
    save(root/'packets.json',(prior/'packets.json').read_bytes())
    rows=records(root)
    old=load(prior/'exclude-from-final.json')
    need(old['material']==f.SEAL and not old['reserved'],'reserve')
    save(root/'exclude-from-final.json',dict(old,development=old['development']+[pin(p) for p in rows.values()]))
    for b in BLOCKS:reference.generate(root,b,phase)
if __name__=='__main__':prep(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
