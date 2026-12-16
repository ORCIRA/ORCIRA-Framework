"""Rebuild every masked assignment, decision and public summary from private submissions."""
from register17 import *
import assess17 as assess
import linkage17 as linked
import replay15
from tempfile import TemporaryDirectory

def timing(root):
    replay15.timing(root/'intake')
    def ordered(*names):
        times=[(root/n).stat().st_mtime_ns for n in names]
        need(times==sorted(times),'submission order')
    for d in root.iterdir():
        if not d.is_dir() or d.name=='intake':continue
        lane=d.name
        if lane[0] in 'AB':
            ordered(lane+'/evidence.txt',lane+'/answers.txt','probes.json')
        elif lane[0] in 'JK':
            ordered('probes.json',lane+'/evidence.txt',lane+'/decisions.txt','judges.json','assessments.json')
        else:
            need(lane in ('P1','P2'),'unknown lane')
            ordered(lane+'/evidence.txt',lane+'/decisions.txt','linkage.json','recheck.json')
    for name in ['recheck.json','assessments.json']:ordered(name,'intake/reviewed.json')

def replay(source,prev,args,issue=False):
    timing(source)
    with TemporaryDirectory() as d:
        root=Path(d)
        def copy_roles(lanes,*files,sub=''):
            for lane in lanes:
                for name in files:put(root/sub,lane,name,(source/sub/lane/name).read_bytes(),True)
        def report(name,value):store(BASE17/'data'/(name+'.json'),encoded(value),False)
        opening=cohort(prev,args[0],args[2:])
        copy_roles(assess.probes(root,prev,opening,True),'answers.txt')
        assess.capture_probes(root,prev,opening,True)
        copy_roles(assess.panels(root,prev,opening,True),'decisions.txt')
        copy_roles(linked.issue_links(root,prev,args[0],opening,True),'decisions.txt')
        report('proof',assess.findings(root,prev,opening,True))
        report('reuse',linked.assess(root,prev,args[0],opening,True))
        intake=root/'intake'
        def restore(*a):copy_roles(*a,sub='intake')
        authors(intake,True)
        restore('ABCDEFGH','cases.txt')
        cases(intake,True)
        restore(family(intake,True),'decisions.txt')
        restore(links(intake,prev,args,True)[1],'decisions.txt')
        collect(intake,prev,args,True)
        restore(reading(intake,True),'opening.txt','locked','review.txt')
        first(intake,True)
        restore(['W1','W2'],'plans.txt')
        follow(intake,True)
        restore(['W1','W2'],'additions.txt')
        restore(mapping(intake,True)[0],'decisions.txt')
        count_questions(intake,True)
        prepare(intake,True)
        restore(['J1','J2'],'opening.txt','locked','rulings.txt')
        resolve(intake,True)
        restore(start(intake,True)[-1],'answers.txt')
        restore(boundary(intake,True)[-1],'answers.txt')
        conditions(intake,True)
        report('intake',record(intake,prev,args,True))
        before=replay15.inventory(source)
        need(before==replay15.inventory(root),'archive drift')
        manifest=''.join(v+'  '+k+'\n' for k,v in sorted(before.items()))
        store(source/'PRIVATE.sha256',manifest,issue)
        result=dict(files=len(before),roles=sum(p.is_dir() and p!=intake for p in root.rglob('*')),digest=digest(manifest.encode()))
        store(BASE17/'data/replay.json',encoded(result),issue)
        print('Reconstructed',result['files'],'files in',result['roles'],'roles')

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[2:])
    replay(root,prev,args,sys.argv[1]=='freeze')
