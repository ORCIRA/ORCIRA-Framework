"""Rebuild all non-author assignments from source submissions in a fresh private directory."""
from stage9 import unkeyed,keyed
from decision9 import *
from launch import commission,launch,release
from reserve9 import verify as carry
from public9 import verify
import subprocess

def report(scope,first,h4,s5,s6,s7,s8,index,dest):
    args=(first,h4,s5,s6,s7,s8)
    dest.mkdir(mode=0o700)
    def copy(roles,items,count=None):
        for g in roles:
            for role in ([g+str(i+1) for i in range(count)] if count else [g]):
                target=dest/role
                target.mkdir(mode=0o700,exist_ok=True)
                for item in items:
                    source=scope/role/item
                    require(source.is_file() and not source.is_symlink(),'raw submission')
                    with (target/item).open('xb') as fh:fh.write(source.read_bytes())
    commission(dest,True)
    copy(LETTERS,['alerts.txt'])
    launch(dest,*args,index)
    copy('PQW',['plans.txt'],5)
    propose(dest,True)
    close(dest,'WPQ',True)
    copy('S',['scope.txt'],5)
    contest(dest,True)
    copy('T',['challenge.txt'],5)
    release(dest)
    copy(LETTERS,['records.txt','skipped.txt'])
    unkeyed(dest,True)
    copy('L',['supplement.txt'],5)
    keyed(dest,True)
    copy(LETTERS,['keys.txt'])
    release_cases(dest,*args)
    copy('W',['additions.txt'],5)
    nominations(dest)
    copy('MN',['match.txt'],3)
    mapping8(dest,True)
    copy('I',['decisions.txt'],2)
    release_links(dest,*args)
    copy('YZ',['opening.txt','locked','review.txt'],5)
    copy('UV',['trigger.txt'],2)
    seal(dest,'readers',True)
    disputes8(dest,authored(dest),True)
    if (dest/'X1').exists():copy('X',['pairs.out'],2)
    copy('JK',['opening.txt','locked','rulings.txt'],3)
    seal(dest,'judges',True)
    result=state(dest,args,True)
    for k,v in result.items():lock(STUDY/'data'/(k+'.json'),v,False)
    verify(STUDY/'data')
    from detail9 import detail,validate
    lock(STUDY/'data/detail.json',detail(dest),False)
    validate()
    lock(STUDY/'data/carry.json',carry(dest,args),False)
    subprocess.run(['node',str(STUDY/'recount9.mjs'),str(dest),str(STUDY/'data'),'check'],check=True)
    def files(d):
        return {str(p.relative_to(d)):digest(p) for p in d.rglob('*') if p.is_file() and p.name!='PRIVATE.sha256'}
    v=files(dest);old=files(scope)
    require(set(v)==set(old),'inventory difference '+str(len(set(v)^set(old))))
    for k in v:require(v[k]==old[k],'changed replay '+Path(k).name)
    print('reproduced',len(v),'files')
if __name__=='__main__':
    os.umask(0o077)
    report(*map(Path,sys.argv[1:]))
