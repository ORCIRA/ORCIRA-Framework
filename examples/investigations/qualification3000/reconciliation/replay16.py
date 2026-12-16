from compare16 import *
import cross16,history16,balance16
from replay15 import inventory
from tempfile import TemporaryDirectory

def timing(root):
    def ordered(*names):
        times=[(root/x).stat().st_mtime_ns for x in names]
        need(times==sorted(times),'incorrect order of issue')
    for d in root.iterdir():
        if not d.is_dir():continue
        lane=d.name
        family=lane[0]
        pre,prompt,reply,pin=next(row for chars,*row in [
            ('AB',None,'evidence','answers','readers'),('CD',None,'anchors','decisions','pairs'),
            ('JK','readers','evidence','decisions','judgments'),('EF','judgments','evidence','answers','subset'),
            ('GH','references','evidence','answers','timelines')] if family in chars)
        ordered(*([pre+'.json'] if pre else []),lane+'/'+prompt+'.txt',lane+'/'+reply+'.txt',pin+'.json')
    ordered('judgments.json','references.json')
    ordered('projections.json','timelines.json')
    ordered('pairs.json','updated.json')

def replay(source,prev,prior,archive,args,issue=False):
    timing(source)
    with TemporaryDirectory() as d:
        root=Path(d)
        first=keys(prev,args)
        def restore(roles,filename):
            for lane in roles:
                put(root,lane,filename,(source/lane/filename).read_bytes(),True)
        def public(name,value):
            store(HERE/'data'/(name+'.json'),encoded(value),False)
        restore(readers(root,first,True),'answers.txt')
        restore(review(root,first,True),'decisions.txt')
        decisions(root,first,True)
        restore(cross16.send(root,first,prev,True),'decisions.txt')
        restore(assign_subset(root,first,True)[0],'answers.txt')
        public('history',history16.reconcile(root,prev,prior,archive,args,True)[0])
        public('active',cross16.cross(root,first,prev,True))
        public('reference',reference(root,prev,first,True))
        public('subsets',subset(root,first,True))
        restore(dispatch(root,first,True)[0],'answers.txt')
        public('context',timeline(root,first,True))
        public('balance',balance16.balance(root))
        before=inventory(source)
        need(before==inventory(root),'reconstruction differs')
        manifest=''.join(v+'  '+k+'\n' for k,v in sorted(before.items()))
        store(source/'PRIVATE.sha256',manifest,issue)
        result=dict(files=len(before),roles=sum(p.is_dir() for p in root.iterdir()),digest=digest(manifest.encode()))
        store(HERE/'data/replay.json',encoded(result),issue)
        print('Reconstructed',result['files'],'files in',result['roles'],'roles')

if __name__=='__main__':
    os.umask(0o077)
    root,prev,prior,archive,*args=map(Path,sys.argv[2:])
    replay(root,prev,prior,archive,args,sys.argv[1]=='freeze')
