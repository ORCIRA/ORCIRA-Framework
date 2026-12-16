from final15 import *
from test_pairs15 import assess,issue_pairs
from tempfile import TemporaryDirectory

def timing(root):
    def ordered(*keys):
        times=[(root/n).stat().st_mtime_ns for n in keys]
        need(times==sorted(times),'out-of-order assignment')
    for n in 'ABCDEFGH':ordered(n+'/AUTHOR.md',n+'/cases.txt','authors.json')
    for folder in root.iterdir():
        if not folder.is_dir():continue
        lane=folder.name
        t=lane[0]
        if t=='P':ordered(lane+'/pairs.txt',lane+'/decisions.txt','comparisons.json')
        if len(lane)==1:continue
        if t in 'XK':ordered('filter.json',lane+'/accounts.txt',lane+'/decisions.txt','audit-links.json')
        if t in 'LMUV':ordered('authors.json',lane+'/accounts.txt',lane+'/decisions.txt','subjects.json','filter.json')
        if t in 'IR':ordered('authors.json','similarity.json',lane+'/new.txt',lane+'/decisions.txt','relations.json','filter.json')
        if t in 'YZJ':
            judge=t=='J'
            ordered('references.json' if judge else 'filter.json',lane+'/alerts.txt',lane+'/opening.txt',lane+'/locked',
                   lane+('/rulings.txt' if judge else '/review.txt'),'rulings.json' if judge else 'references.json')
        if t=='W':
            ordered('filter.json',lane+'/prompts.txt',lane+'/plans.txt','frozen-plan.json',lane+'/evidence.txt',
                    lane+'/additions.txt','frozen-extra.json')
        if t=='G':ordered('frozen-extra.json',lane+'/material.txt',lane+'/decisions.txt','discovery.json')
        if t=='N':
            early=lane in ('N1','N2')
            ordered('resolved.json' if early else 'boundary-readers.json',lane+'/tasks.txt',lane+'/answers.txt',
                   'boundary-readers.json' if early else 'boundary-judges.json')
    for name in ['discovery','rulings','boundary-judges']:ordered(name+'.json','reviewed.json')

def inventory(root):
    need(not any(p.is_symlink() for p in root.rglob('*')),'symbolic link in archive')
    return {str(p.relative_to(root)):digest(p.read_bytes()) for p in root.rglob('*') if p.is_file() and p.name!='PRIVATE.sha256'}

def replay(source,prev,args,issue=False):
    timing(source)
    with TemporaryDirectory() as d:
        root=Path(d)
        def copy_roles(lanes,*files):
            for lane in lanes:
                for f in files:put(root,lane,f,(source/lane/f).read_bytes(),True)
        authors(root,True)
        copy_roles(issue_pairs(root,True)[1],'decisions.txt')
        store(HERE/'data/controls.json',encoded(assess(root,True)),False)
        copy_roles('ABCDEFGH','cases.txt')
        cases(root,True)
        copy_roles(family(root,True),'decisions.txt')
        copy_roles(links(root,prev,args,True)[1],'decisions.txt')
        collect(root,prev,args,True)
        copy_roles(challenges(root,True),'decisions.txt')
        copy_roles(reading(root,True),'opening.txt','locked','review.txt')
        first(root,True)
        copy_roles(['W1','W2'],'plans.txt')
        follow(root,True)
        copy_roles(['W1','W2'],'additions.txt')
        copy_roles(mapping(root,True)[0],'decisions.txt')
        count_questions(root,True)
        prepare(root,True)
        copy_roles(['J1','J2'],'opening.txt','locked','rulings.txt')
        resolve(root,True)
        copy_roles(start(root,True)[-1],'answers.txt')
        copy_roles(boundary(root,True)[-1],'answers.txt')
        conditions(root,True)
        store(HERE/'data/intake.json',encoded(record(root,prev,args,True)),False)
        store(HERE/'data/contrast.json',encoded(finalize(root,prev,args,True)),False)
        before=inventory(source)
        need(before==inventory(root),'private archive mismatch')
        manifest=''.join(v+'  '+k+'\n' for k,v in sorted(before.items()))
        store(source/'PRIVATE.sha256',manifest,issue)
        result=dict(files=len(before),roles=sum(f.is_dir() for f in root.iterdir()),digest=digest(manifest.encode()))
        store(HERE/'data/replay.json',encoded(result),issue)
        print('Reconstructed',result['files'],'files in',result['roles'],'roles')

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[2:])
    replay(root,prev,args,sys.argv[1]=='freeze')
