"""Run both frozen inputs through the original exhaustive navigation checks."""
import json,subprocess,tempfile
from pathlib import Path
from receiver import DIGEST,HERE,PARENT
def run(path,base,expected,size):
    js=(HERE.parent/'qualification3000/paths.mjs').read_text().replace('../v11/',f'../{base}/')
    subprocess.run(['node','--input-type=module','-',str(path)],input=js,text=True,cwd=HERE,check=True)
    report={k:json.loads((path/(k+'.json')).read_bytes()) for k in ('structure','witnesses','links','misses')}
    s=report['structure']
    if (s['pin'],s['contexts'],s['edges'],len(report['misses']))!=(expected,*size,0):raise ValueError('topology')
    return report
def compare(save=False):
    with tempfile.TemporaryDirectory() as p:
        path=Path(p)
        before=run(path,'v11',PARENT,(532,1404))
        after=run(path,'v15',DIGEST,(533,1405))
        for kind in ('links','witnesses'):
            a,b=({x['id']:x for x in data[kind]} for data in (before,after))
            delta={k for k in a if b.get(k)!=a[k]}
            print(kind,'new',set(b)-set(a),'changed',sorted(delta)[:8])
            if set(b)-set(a)!=({'statement'} if kind=='witnesses' else {'display-yes-statement'}):raise ValueError(kind)
            if delta!=({'display'} if kind=='witnesses' else set()):raise ValueError('unexpected structural differences')
        raw=(json.dumps(after['structure'],indent=2)+'\n').encode()
        dest=HERE/'structure.json'
        if save:dest.write_bytes(raw)
        if dest.read_bytes()!=raw:raise ValueError('structure report drift')
if __name__=='__main__':
    import sys
    compare('--write' in sys.argv)
