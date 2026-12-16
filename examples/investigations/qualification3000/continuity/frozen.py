"""The exact nomination set distributed to scope editors takes precedence over later edits."""
from early import *
import prepare
collect_final=batch.collect

def frozen(root,which,issue=False):
    if which!='PQ':return collect_final(root,which,issue)
    original=read(root/'plans-PQ.json')
    hashes=read(HERE/'data/nomination-lock.json')
    require(digest(root/'plans-PQ.json')==hashes['frozen'] and digest(root/'commit-WPQ.json')==hashes['submissions'],'input version drift')
    a=batch.plan_materials(root)
    changes=Counter()
    for role,x in original.items():
        require(x.keys()==a.keys(),'missing nomination')
        for lane,ids in batch.roster(a,role):
            y=batch.plans(root/lane)
            require(list(y)==ids,'later assignment drift')
            for k,v in y.items():
                if x[k]!=v:changes[lane]+=1
    require(changes==Counter(Q4=10,Q5=7),'unrecorded nomination edit')
    return original

batch.collect=frozen
prepare.collect=frozen

def verify_opening(d,issue=False):
    committed=read(HERE/'data/nomination-lock.json')
    require(launch.close(d,'WPQ',False)==dict(P=590,Q=586,W=549),'revision counts')
    batch.propose(d,issue)
    require([digest(d/('S'+str(i))/'prompts.txt') for i in range(1,6)]==committed['issued'],'editor view mismatch')

def challenge(d):
    verify_opening(d)
    launch.contest(d,True)
    print('original consolidated issues',sum(len(v['claims']) for v in read(d/'scope-base.json').values()))

if __name__=='__main__':
    os.umask(0o077)
    mode,d=sys.argv[1],Path(sys.argv[2])
    if mode=='challenge':challenge(d)
    elif mode=='check':verify_opening(d)
    else: issue(d,mode)
