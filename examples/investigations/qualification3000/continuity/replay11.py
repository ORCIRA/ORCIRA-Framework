"""Obtain the frozen and the final lists from different receipts. Reproduce only under private access."""
from audit11 import *
from lineage11 import views,review_pairs
from tempfile import TemporaryDirectory
import shutil

def inventory(root):
    return {str(p.relative_to(root)):digest(p) for p in sorted(root.rglob('*')) if p.is_file() and p.name!='PRIVATE.sha256'}

def manifest(root,issue):
    path=root/'PRIVATE.sha256'
    if issue:
        with path.open('x') as f:
            for k,sig in inventory(root).items():f.write(sig+'  '+k+'\n')
    recorded={k:h for h,k in (l.split('  ',1) for l in path.read_text().splitlines())}
    require(inventory(root)==recorded,'protected archive drift')
    return digest(path)

def rebuild(root,args,index,dest,phase='all'):
    from frozen import challenge
    dest.mkdir(mode=0o700)
    def copy(roles,files,n=None):
        for c in roles:
            for name in ([c+str(i+1) for i in range(n)] if n else [c]):
                target=dest/name
                target.mkdir(mode=0o700,exist_ok=True)
                for item in files:
                    p=root/name/item
                    require(p.is_file() and not p.is_symlink(),'missing submission')
                    with (target/item).open('xb') as f:f.write(p.read_bytes())
    def compare(all_expected=False):
        rebuilt=inventory(dest);actual=inventory(root)
        require(not all_expected or actual.keys()==rebuilt.keys(),'inventory sizes '+str((len(actual),len(rebuilt))))
        for k,v in rebuilt.items():require(actual.get(k)==v,'replay mismatch '+Path(k).name)
        print('identical replay',len(rebuilt))
    start(dest,True)
    copy(LETTERS,['alerts.txt'])
    opening(dest,args,index)
    copy('PQW',['plans.txt'],5)
    launch.close(dest,'WPQ',True)
    with (dest/'plans-PQ.json').open('xb') as f:f.write((root/'plans-PQ.json').read_bytes())
    verify_opening(dest,True)
    copy('S',['scope.txt'],5)
    challenge(dest)
    copy('T',['challenge.txt'],5)
    release(dest)
    screen(dest,True)
    copy('G',['delta.txt'],2)
    lock(dest/'delta.json',screen(dest,False)[2],True)
    if phase=='opening':return compare()
    copy(LETTERS,['records.txt','skipped.txt'])
    issue(dest,'records')
    copy('L',['supplement.txt'],5)
    issue(dest,'keys')
    copy(LETTERS,['keys.txt'])
    views(dest,*args)
    if phase=='keys':return compare()
    copy('W',['additions.txt'],5)
    route.nominations(dest)
    copy('MN',['match.txt'],3)
    route.mapping8(dest,True)
    copy('I',['decisions.txt'],2)
    review_pairs(dest,stage9.authored(dest),args,True)
    copy('X',['pairs.out'],2)
    copy('UV',['trigger.txt'],2)
    copy('YZ',['opening.txt','locked','review.txt'],5)
    route.seal(dest,'readers',True)
    route.disputes8(dest,stage9.authored(dest),True)
    copy('JK',['opening.txt','locked','rulings.txt'],3)
    route.seal(dest,'judges',True)
    result=state(dest,args,True)
    for k,v in result.items():lock(DATA/(k+'.json'),v,False)
    compare(True)
    complete(dest,args,False)
    if phase=='all':manifest(root,False)

if __name__=='__main__':
    os.umask(0o077)
    root,*args,index=map(Path,sys.argv[2:])
    with TemporaryDirectory() as t:
        rebuild(root,args,index,Path(t)/'scratch',sys.argv[1])
