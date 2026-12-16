"""Reconstruct the complete projections and sealed research results in a new private directory."""
from decision import *
from start import launch,release,commission
from dispatch import release_cases,release_links,release_disputes,compare
from reserve7 import verify as verify_reserve
from public7 import verify
from custody import take
import subprocess

def report(scope,first,h4,s5,s6,index,dest):
    args=(first,h4,s5,s6)
    dest.mkdir(mode=0o700)
    def copy(roles,items,count=None):
        for g in roles:
            for role in ([g+str(i+1) for i in range(count)] if count else [g]):
                target=dest/role
                target.mkdir(exist_ok=True)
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
    copy(LETTERS,['cases.txt','skipped.txt'])
    release_cases(dest,*args)
    copy('MN',['match.txt'],3)
    compare(dest)
    copy('I',['decisions.txt'],2)
    release_links(dest,*args)
    copy('YZ',['opening.txt','locked','review.txt'],5)
    copy('UV',['trigger.txt'],2)
    release_disputes(dest)
    copy('X',['pairs.out'],2)
    copy('JK',['opening.txt','locked','rulings.txt'],3)
    for key,group,n in [('readers','YZ',5),('judges','JK',3)]:
        lock(dest/(key+'-opening.json'),take(dest,[g+str(i) for g in group for i in range(1,n+1)]),True)
    result=state(dest,args,True)
    for k,v in result.items():lock(STUDY/'data'/(k+'.json'),v,False)
    verify(STUDY/'data')
    lock(STUDY/'data/carry.json',verify_reserve(dest,args),False)
    subprocess.run(['node',str(STUDY/'recount7.mjs'),str(dest),str(STUDY/'data'),'check'],check=True)
    def files(d):
        return {str(p.relative_to(d)):digest(p) for p in d.rglob('*') if p.is_file() and p.name!='PRIVATE.sha256'}
    v=files(dest);old=files(scope)
    require(set(v)==set(old),'inventory difference '+str(len(set(v)^set(old))))
    for k in v:require(v[k]==old[k],'changed replay '+Path(k).name)
    print('reproduced',len(v),'files')
if __name__=='__main__':
    os.umask(0o077)
    report(*map(Path,sys.argv[1:]))
