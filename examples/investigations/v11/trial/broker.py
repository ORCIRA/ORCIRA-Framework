"""Generate isolated work folders and run one serial socket per independent reading."""
import json
import os
import shutil
import socketserver
import sys
import time
from threading import Thread

from engine import HERE, Path, Desk, case, replay, intro, Q, ENTRY, digest

# Shuffle within each pair, so lane numbering conveys neither the hidden key nor the paired lane.
ORDER = sorted([(i,arm) for i in range(1,13) for arm in ('open','guided')],key=lambda v:digest(['11',v]))
LANES = {f'L{j:02}':v for j,v in enumerate(ORDER,1)}
INDEX = ''.join(f"{k}\t{q['metadata']['domain']}\t{q['prompt']}\n" for k,q in Q.items())
CRITERIA = json.dumps({k:dict(prompt=q['prompt'],criteria=q['assessmentCriteria'],usage=q['metadata']['usage'],
                 parameters=list(q['parameters']),entry=k in ENTRY,requires=q['metadata'].get('resumePrerequisites',[]))
                       for k,q in Q.items()},ensure_ascii=False,indent=1)


def inform(path, d):
    shutil.copyfile(HERE/'desk.py',path/'desk.py')
    (path/'alert.txt').write_text(intro(d.c,d.arm))
    instruction = ('Discover material questions from the alert yourself. Report the relevant findings you actually established, including unresolved ones. No prescribed number or order.'
                   if d.arm=='open' else 'Address each assigned claim. Report exactly one visit per claim in the assigned order with matching polarity and scope. Additional intermediate findings are allowed.')
    (path/'task.txt').write_text((HERE/'task.txt').read_text()+'\n'+instruction+'\n')
    if d.plan:
        (path/'index.tsv').write_text(INDEX)
        (path/'criteria.json').write_text(CRITERIA)


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        srv=self.server
        try:
            args=json.loads(self.rfile.readline(64000))
            if not isinstance(args,list) or not args or not all(isinstance(x,str) for x in args):
                raise ValueError('Expected arguments')
            out=srv.d.run(args)
            if args[0]!='status':
                tmp=srv.log.with_suffix('.tmp')
                tmp.write_text(json.dumps(srv.d.log,ensure_ascii=False,indent=1)+'\n')
                os.replace(tmp,srv.log)
                if args[0]=='plan':
                    inform(srv.file.parent,srv.d)
        except (ValueError,IndexError,TypeError) as exc:
            out='Not recorded. '+str(exc)
        self.wfile.write((json.dumps(out)+'\n').encode())


def serve(root):
    servers=[]
    (root/'logs').mkdir(exist_ok=True,parents=True)
    try:
        for lane,(i,arm) in LANES.items():
            p=root/lane
            p.mkdir(exist_ok=True)
            log=root/'logs'/(lane+'.json')
            d=replay(case(i),arm,json.loads(log.read_bytes()),False) if log.exists() else Desk(case(i),arm)
            inform(p,d)
            f=p/'desk.sock'
            server=socketserver.UnixStreamServer(str(f),Handler)
            server.d,server.file,server.log=d,f,log
            Thread(target=server.serve_forever,kwargs={'poll_interval':0.1},daemon=True).start()
            servers.append(server)
        print('Ready',len(servers),flush=True)
        while not (root/'close').exists():
            time.sleep(1)
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()
            server.file.unlink(missing_ok=True)


if __name__=='__main__':
    serve(Path(sys.argv[1]).resolve())
