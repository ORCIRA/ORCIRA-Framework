"""Recreate the role packets from predeclared inputs. No blind answer key is distributed."""
from pathlib import Path
import json,sys,hashlib,shutil
from freeze import verify,graph,here
inp=here/'inputs'
def read(p):return json.loads(p.read_bytes())
def write(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def check(folder,manifest='SHA256SUMS'):
    for line in (folder/manifest).read_text().splitlines():
        h,f=line.split('  ',1)
        if hashlib.sha256((folder/f).read_bytes()).hexdigest()!=h:raise ValueError(f)
    verify()
def make(out):
    check(inp)
    roles=read(inp/'roles.json')
    e=read(inp/'evidence.json')
    for role in roles:
        for part in [0,1]:
            code=role+str(part+1)
            d=out/code
            write(d/'evidence.json',e[part::2])
            shutil.copyfile(graph,d/'graph.json')
            (d/'task.txt').write_text(roles[role]+'\n\n'+(inp/'task.txt').read_text())
if __name__=='__main__':make(Path(sys.argv[1]))
