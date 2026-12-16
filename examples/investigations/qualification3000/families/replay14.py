"""Recreate each assignment and result, copying only submitted responses and receipts."""
from close14 import *
from tempfile import TemporaryDirectory

def files(root):
    return {p.relative_to(root).as_posix():digest(p.read_bytes()) for p in root.rglob('*')
            if p.is_file() and p.name!='PRIVATE.sha256'}

def chronological(root):
    def before(*names):
        times=[(root/p).stat().st_mtime_ns for p in names]
        need(all(x<=y for x,y in zip(times,times[1:])),'order changed')
    for role in 'ABCD':
        before(role+'/AUTHOR.md',role+'/cases.txt','authors.json')
    for p in root.iterdir():
        if not p.is_dir():continue
        n=p.name
        if n[0] in 'KLMUV':
            lock='calibration.json' if n[0]=='K' else 'initial-ratings.json' if n[0] in 'LM' else 'final-ratings.json'
            before(n+'/accounts.txt',n+'/decisions.txt',lock)
            if n[0] in 'LM':before('calibration-status.json','authors.json',n+'/accounts.txt')
            if n[0] in 'UV':before('initial-ratings.json',n+'/accounts.txt')
        if n[0] in 'YZJ':
            judge=n.startswith('J')
            before('references.json' if judge else 'authors.json',n+'/alerts.txt',n+'/opening.txt',n+'/locked',
                   n+('/rulings.txt' if judge else '/review.txt'),'rulings.json' if judge else 'references.json')
        if n.startswith('W'):
            before('authors.json',n+'/prompts.txt',n+'/plans.txt','frozen-plan.json',n+'/evidence.txt',
                   n+'/additions.txt','frozen-extra.json')
        if n.startswith('G'):before('frozen-extra.json',n+'/material.txt',n+'/decisions.txt','discovery.json')
        if n.startswith('I'):before('similarity.json',n+'/new.txt',n+'/decisions.txt','origins.json')
        if n.startswith('N'):
            early=n in ('N1','N2')
            before('inventory.json' if early else 'boundary-readers.json',n+'/tasks.txt',n+'/answers.txt',
                   'boundary-readers.json' if early else 'boundary-judges.json')
    for lock in ['references','rulings','origins','discovery','final-ratings']:
        before(lock+'.json','inventory.json','reviewed.json')


def replay(source,prev,hist,args,freeze):
    chronological(source)
    with TemporaryDirectory() as folder:
        root=Path(folder)
        def transfer(lanes,*names):
            for lane in lanes:
                for name in names:
                    put(root,lane,name,(source/lane/name).read_bytes(),True)
        writers(root,True)
        for lane in ['K1','K2']:assign(root,lane,controls()[0],True)
        transfer(['K1','K2'],'decisions.txt')
        calibrate(root,True)
        transfer('ABCD','cases.txt')
        authored(root,True)
        transfer(reading(root,True),'opening.txt','locked','review.txt')
        ref.prepare(root,True)
        transfer(['J1','J2'],'opening.txt','locked','rulings.txt')
        ref.resolve(root,True)
        d.opening(root,True)
        transfer(['W1','W2'],'plans.txt')
        d.more(root,True)
        transfer(['W1','W2'],'additions.txt')
        transfer(d.mapping(root,True)[0],'decisions.txt')
        count_questions(root,True)
        transfer(family(root,prev,args,True),'decisions.txt')
        transfer(referral(root,prev,args,True)[-1],'decisions.txt')
        domain_results(root,prev,args,True)
        _,views=l.links(root,hist,args,True)
        transfer(views,'decisions.txt')
        received(root,views,l.check_links.check,'origins',True)
        result=oversight(root,hist,prev,args,True)
        store(HERE/'data/results.json',encoded(result),False)
        transfer(start(root,True)[-1],'answers.txt')
        transfer(review(root,True)[-1],'answers.txt')
        other=finish(root,True)
        other['shared']=overlap(root,prev,args)
        store(HERE/'data/boundary.json',encoded(other),False)
        initial=files(source)
        need(initial==files(root),'archive failed full replay')
        manifest=''.join(f'{initial[k]}  {k}\n' for k in sorted(initial))
        store(source/'PRIVATE.sha256',manifest,freeze)
        print('Exact reconstruction',len(initial),'files including',sum(p.is_dir() for p in root.iterdir()),'roles')
        store(HERE/'data/replay.json',encoded(dict(files=len(initial),sha256=digest(manifest.encode()))),freeze)

if __name__=='__main__':
    os.umask(0o077)
    src,prev,hist,*args=map(Path,sys.argv[2:])
    replay(src,prev,hist,args,sys.argv[1]=='freeze')
