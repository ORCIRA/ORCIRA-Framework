"""Rebuild all projections and receipts from the restricted originals, writing to an empty lane."""
from trial_summary import *
from baseline import screen
from counts import public
import subprocess

def repeat(src,first,prev,last,index,out):
    pins()
    out.mkdir(mode=0o700)
    def copy(roles,files,n=None):
        for name in roles:
            for role in ([name+str(i+1) for i in range(n)] if n else [name]):
                target=out/role
                target.mkdir(mode=0o700,parents=True,exist_ok=True)
                for item in files:
                    path=src/role/item
                    require(path.is_file() and not path.is_symlink(),'missing submission')
                    with (target/item).open('xb') as f:f.write(path.read_bytes())
    copy(LETTERS,['assignment.txt','ALERT.md','alert.py','alerts.txt'])
    plan_materials(out,True)
    screen(out,first,prev,last,index,True)
    copy('PQW',['plans.txt'],5)
    propose(out,True)
    close(out,'PQW',True)
    copy('S',['scope.txt'],5)
    contest(out,True)
    copy('T',['challenge.txt'],5)
    freeze(out,True)
    mapper_inputs(out,True)
    issue_inputs(out,True)
    copy('MN',['match.txt'],3)
    mappings(out,True)
    copy(LETTERS,['cases.txt','skipped.txt'])
    v=authored(out,True)
    evidence_readers(out,v,True)
    identities(out,v,first,prev,last,True)
    copy('I',['decisions.txt'],2)
    copy('YZ',['opening.txt','locked','review.txt'],5)
    review_material(out,True)
    copy('JK',['opening.txt','locked','rulings.txt'],3)
    result=compute(out,first,prev,last,True)
    public_dir=BASE/'data'
    for key,x in result.items():require(x==read(public_dir/(key+'.json')),'public mismatch')
    public(public_dir)
    subprocess.run(['node',str(BASE/'recount.mjs'),str(out),str(public_dir),'check'],check=True)
    files=[p for p in out.rglob('*') if p.is_file()]
    for item in files:require(digest(item)==digest(src/item.relative_to(out)),'replayed file mismatch '+item.name)
    print('replayed',len(files),'files')

if __name__=='__main__':
    os.umask(0o077)
    repeat(*map(Path,sys.argv[1:]))
