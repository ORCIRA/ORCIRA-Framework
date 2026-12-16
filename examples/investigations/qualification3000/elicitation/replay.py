"""Create a new projection tree, read only prior submissions, compare the resulting commitments."""
from panels import *
from custody import capture
from names import names
from mapping import projected
from rulings import review_material
from scoring import audit
sys.path.insert(0,str(BASE))
from public import verify
from omission import summary
from diagnostics import verify as verify_more
import subprocess

def validate_opening(root):
    signatures=read(root/'opening-lock.json')
    require(commit(signatures)=='a231c48032addf02b7e33cc5eb9dc0d970db9c540317ef2ce915efe83cfbf8bf','opening commitment')
    require(all(sig==digest(root/r/'opening.txt') for r,sig in signatures.items()),'changed plan')

def repeat(source,previous,earlier,index,dest):
    pins()
    dest.mkdir(mode=0o700)
    def copy(role,files):
        target=dest/role
        target.mkdir(mode=0o700,parents=True,exist_ok=True)
        for name in files:
            require(not (target/name).exists(),'collision')
            shutil.copyfile(source/role/name,target/name)
    for letter in 'ABCDEFGH': copy(letter,['assignment.txt','ALERT.md','alert.py','alerts.txt'])
    plan_materials(dest,True)
    names(dest,earlier,index,previous,True)
    for role in 'PQ':
        for i in range(1,5): copy(role+str(i),['plans.txt'])
    evidence(dest,True)
    copy('Q4/later',['alerts.txt','plans.txt'])
    copy('.',['exception.json'])
    capture(dest)
    for letter in 'ABCDEFGH': copy(letter,['cases.txt','skipped.txt'])
    cases=authored(dest,True)
    projected(dest,cases,True)
    evidence_readers(dest,cases,True)
    identities(dest,cases,previous,earlier,True)
    for role in 'MN':
        for i in range(1,3): copy(role+str(i),['ratings.txt','GAPS.md','gaps.py','gaps.txt'])
    for role in 'YZ':
        for i in range(1,5): copy(role+str(i),['opening.txt','locked','review.txt'])
    copy('.',['opening-lock.json'])
    validate_opening(dest)
    for role in ['I1','I2']: copy(role,['decisions.txt'])
    review_material(dest,True)
    for role in 'JK':
        for i in [1,2]: copy(role+str(i),['opening.txt','locked','rulings.txt'])
    data=audit(dest,previous,earlier,True)
    for item in dest.rglob('*'):
        if item.is_file():
            require(digest(item)==digest(source/item.relative_to(dest)),'replayed file mismatch '+item.name)
    public=BASE/'data'
    for name,x in data.items():
        require(json.loads(json.dumps(x))==read(public/(name+'.json')),'summary mismatch')
    verify(public)
    verify_more(public)
    require(summary(dest)==read(public/'omissions.json'),'changed references')
    subprocess.run([sys.executable,'-B',str(BASE/'crosscheck.py'),'check',str(dest),str(previous),str(earlier),str(public)],check=True)
    subprocess.run([sys.executable,'-B',str(BASE/'profile_check.py'),'check',str(dest),str(previous),str(earlier),str(public)],check=True)
    subprocess.run(['node',str(BASE/'recount.mjs'),str(dest),str(public)],check=True)
    print('replayed files',sum(p.is_file() for p in dest.rglob('*')))

if __name__=='__main__':
    os.umask(0o077)
    repeat(*map(Path,sys.argv[1:]))
