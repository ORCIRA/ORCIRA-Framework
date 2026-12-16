"""One isolated local socket per reader. Only the operator can see the key."""
from engine import *
from threading import Thread
import socketserver,sys,shutil,os

# Each reader receives ONE case. No reader crosses conditions.
ASSIGNMENTS={'L1':(1,'graph'),'L2':(2,'catalog'),'L3':(4,'graph'),'L4':(5,'catalog'),'L5':(3,'graph'),
             'L6':(1,'catalog'),'L7':(2,'graph'),'L8':(4,'catalog'),'L9':(5,'graph'),'L10':(3,'catalog')}
def verify(case):
    keys=case['key'];sources=case['sources'];ids={s['id']for s in sources}
    assert len(ids)==len(sources)==8 and not ids&{'A','U','X'}
    assert len(case['claims'])==5
    assert sum(not s['needs']for s in sources)==4
    d=Desk(case,'graph')
    for stage in ('before','after'):
        for _ in range(8):d.exhibits.update(d.available())
        assert len(d.exhibits)==(8 if stage=='before'else 10)
        assert len(keys[stage])==5
        for v,*refs in keys[stage]:
            assert v in ['yes','no','unknown'] and refs and set(refs)<=d.exhibits.keys()
        d.exhibits['U']=case['update']
    changes=[i for i,(a,b)in enumerate(zip(keys['before'],keys['after']),1) if a[0]!=b[0]]
    assert changes==keys['changes']and len(changes)>=2
    assert all(0<i<=5 and 0<j<=5 and i!=j for i,j in keys['reuse'])
def materialize(lane,desk):
    lane.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(D/'desk.py',lane/'desk.py')
    (lane/'alert.txt').write_text(start(desk.case)+'\n\n'+desk.menu()+'\n')
    (lane/'task.txt').write_text((D/'task.txt').read_text()+(
        '\nYou have the connected Core. The desk shows direct links after each answer. routes.tsv lists all legal links. If none fit, start independently and record any genuinely missing test. A route never proves its target.\n'
        if desk.arm=='graph' else
        '\nYou have the Core question catalog without the link map. Use FROM to name an earlier visit that actually motivated a new question where appropriate, otherwise 0 for an independent start.\n'))
    (lane/'index.tsv').write_text(''.join(f"{k}\t{q['metadata']['domain']}\t{q['prompt']}\n"for k,q in Q.items()))
    # Entry eligibility belongs to the connection map. Keep the control free to choose.
    info={k:{**{f:q[f]for f in ('prompt','assessmentCriteria','applicabilityCriteria','evidenceRequirements')},
             'fields':list(q['parameters']),'usage':q['metadata']['usage']} for k,q in Q.items()}
    if desk.arm=='graph':
        for k in Q:
            info[k]['entry']='start' if k in FRESH else 'resume' if k in RESUME else 'linked'
            info[k]['requires']=Q[k]['metadata'].get('resumePrerequisites',[])
        (lane/'routes.tsv').write_text(''.join(f"{s}\t{a}\t{t}\t{e['metadata']['leadBasis']}\n" for (s,a,t),e in E.items()))
        (lane/'entries.txt').write_text('Independent starts\n'+' '.join(sorted(FRESH))+'\nOther starts need proof as in criteria.json.\n')
    (lane/'criteria.json').write_text(json.dumps(info,ensure_ascii=False,indent=1))
class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        srv=self.server
        try:
            args=json.loads(self.rfile.readline(64000))
            if not isinstance(args,list) or not args or not all(isinstance(t,str)for t in args):raise ValueError('Use command arguments')
            out=srv.desk.run(args)
            if args!=['status']:
                path=srv.path
                tmp=path.with_suffix('.tmp')
                tmp.write_text(json.dumps(srv.desk.log,ensure_ascii=False,indent=1)+'\n')
                os.replace(tmp,path)
        except (ValueError,TypeError,IndexError)as e:out='Not recorded. '+str(e)
        self.wfile.write((json.dumps(out)+'\n').encode())
def serve(parent):
    parent.mkdir(parents=True,exist_ok=True)
    logs=parent/'logs';logs.mkdir(exist_ok=True)
    servers=[]
    for k,(i,arm) in ASSIGNMENTS.items():
        case=load(i);verify(case)
        lane=parent/k
        path=logs/(k+'.json')
        desk=rerun(case,arm,json.loads(path.read_bytes())) if path.exists()else Desk(case,arm)
        materialize(lane,desk)
        file=lane/'desk.sock'
        if file.exists():raise RuntimeError('Use a new exercise folder')
        srv=socketserver.UnixStreamServer(str(file),Handler)
        srv.desk=desk;srv.path=path;srv.file=file
        Thread(target=srv.serve_forever,daemon=True).start()
        servers.append(srv)
    print('Listening on',len(servers),'local exercise desks',flush=True)
    import time
    try:
        while not (parent/'close').exists():time.sleep(1)
    finally:
        for srv in servers:
            srv.shutdown();srv.server_close();srv.file.unlink(missing_ok=True)
if __name__=='__main__':serve(Path(sys.argv[1]).resolve())
