"""Repeat only the five reviewed in-memory simulations and verify byte-for-byte evidence."""
import ast,subprocess,sys,tempfile,os
from pathlib import Path
from run import need,save,f,author,load
def check(folder):
    raw=(folder/'make.py').read_bytes()
    modules=set()
    for item in ast.walk(ast.parse(raw)):
        if isinstance(item,ast.ImportFrom):modules.add(item.module)
        if isinstance(item,ast.Import):modules.update(a.name for a in item.names)
    need(modules<=set('collections datetime statistics math itertools json hashlib sqlite3'.split()),'unexpected import')
    expected=(folder/'cases.txt').read_bytes()
    with tempfile.TemporaryDirectory() as temp:
        code=Path(temp)/'make.py'
        code.write_bytes(raw)
        result=subprocess.run([sys.executable,'-I','-S','-B','make.py'],cwd=temp,env={'LC_ALL':'C'},capture_output=True,timeout=15)
        need(result.returncode==0,'replay unsuccessful '+folder.name)
        need(sorted(p.name for p in Path(temp).iterdir())==['cases.txt','make.py'],'unexpected output')
        need((Path(temp)/'cases.txt').read_bytes()==expected,'evidence changed')
    return dict(program=f.digest(raw),output=f.digest(expected),cases=len(author.parse(folder/'cases.txt')))
if __name__=='__main__':
    os.umask(0o077)
    root=Path(sys.argv[1])
    programs={k:check(root/('Author'+k)) for k in 'ABCDE' if (root/('Author'+k)/'cases.txt').exists()}
    print('reproduced',sorted(programs))
    if len(programs)==5:save(root/'replay.json',programs)
    elif len(sys.argv)==2:raise ValueError('missing source')
