"""Offline workshop runner. One server owns evidence, write-once logs and staged reveal."""
from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
import sys,json,os,time,selectors,socket,tempfile,copy
HERE=Path(__file__).resolve().parent
DIGEST={'11':'8bfef45a2e0e7ac218dc01e9377925aa5d46a197c8f1d9b94690c9ebe0146003',
        '12':'88274fdfb435a62cbb81db7efc8d7e597b52d10f09082f36ff4bdf15d5d46060'}
SEAL='459f15907c2e13d476b5e4b45b276e22ee12c5fe3001d535f518adbfb76e71eb'
ARMS=('11','12','N','G11','G12')
STAGES=['open','plan','report','update','update','done']
def need(cond,message):
    if not cond:raise ValueError(message)
def digest(raw):return sha256(raw).hexdigest()
def encode(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def pin(x):return digest(encode(x))
def load(p):return json.loads(p.read_bytes())
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    raw=x if isinstance(x,bytes) else encode(x)
    if p.exists():need(p.read_bytes()==raw,'commitment mismatch '+p.name)
    else:
        with p.open('xb') as f:f.write(raw)
def records(folder):
    p=folder/'stage-100.canonical.json'
    need(digest(p.read_bytes())==SEAL,'opening seal')
    data=load(p)
    rows=[data['packets'][v['position']] for v in data['register']]
    need(len(rows)==len({r['event'] for r in data['register']})==100,'original events')
    need([pin(p) for p in rows]==data['ordering'],'original order')
    return dict(enumerate(rows,1))
def short(s):return s.split(':')[-1]
class Graph:
    def __init__(self,v):
        raw=(HERE.parent.parent/('v'+v)/'shared/core.definition.json').read_bytes()
        need(digest(raw)==DIGEST[v],'definition')
        p=json.loads(raw);self.version=v
        self.q={short(t['id']):t for t in p['questions']}
        self.entry=set(map(short,p['entryQuestionIds']))
        self.next=defaultdict(list)
        for edge in p['transitions']:
            self.next[short(edge['sourceQuestionId']),edge['guardOutcome'][0]].append((short(edge['targetQuestionId']),edge['metadata']))
        self.policy=p['metadata'].get('investigationRequirements',{})
        self.index=''.join(t+'\t'+('entry' if t in self.entry else 'linked')+'\t'+row['prompt']+'\n' for t,row in self.q.items())
    def edges(self,q,a,all_routes=False):
        need(q in self.q and a in ('y','n','u'),'Use ID then y, n or u')
        options=self.next.get((q,a),[])
        cap=len(options) if all_routes else self.policy.get('initialOptionalGroups',len(options))
        rows=[q+' '+a+' / '+str(len(options))+' linked leads. Check scope and bindings separately.']
        for target,m in options[:cap]:
            rows.append(target+' '+self.q[target]['prompt']+' '+str(m.get('leadBasis',''))+' '+str(m.get('guidance','')))
        if cap<len(options):rows.append('Use all instead of links for the remainder.')
        return '\n'.join(rows)
GRAPHS={n:Graph(n) for n in DIGEST}
def active(p,i):
    obs={s:r['label']+' / '+r['text'] for s,r in p['sources'].items()}
    for u in p['updates'][:i]:
        del obs[u['withdraws']];obs[u['id']]=u['text']
    return obs
def allocation(rows):
    table={}
    for block in range(20):
        group=list(range(5*block+1,5*block+6))
        update=min(group,key=lambda n:pin(['field1',pin(rows[n])]))
        for j,arm in enumerate(sorted(ARMS,key=lambda a:pin([block,a]))):
            lane=f'W{block+1:02}{j+1}'
            order=sorted(group,key=lambda n:pin([lane,n]))
            table[lane]=dict(arm=arm,correction=update,codes={pin([lane,n])[:5]:n for n in order})
            need(len(table[lane]['codes'])==5,'alias collision')
    return table
def closure(report,retired):
    affected=set()
    for n,row in sorted(report.items()):
        if retired in row['refs'] or affected.intersection(row['uses']):affected.add(n)
    return affected
def fields(s):return [v.strip() for v in s.split('|')]
def lines(text):return [fields(s) for s in text.splitlines() if s.strip()]
class Run:
    def __init__(self,info,rows):
        self.arm=info['arm'];self.g=GRAPHS.get(self.arm.lstrip('G'))
        self.ps={c:rows[i] for c,i in info['codes'].items()}
        self.changed=next(c for c,i in info['codes'].items() if i==info['correction'])
        self.stages=[];self.current={c:{} for c in self.ps}
    def prompt(self):
        n=len(self.stages)
        if n==0:
            text=[]
            for c,p in self.ps.items():
                text.append(c+' | '+p['org']+' | '+p['day']+' '+p['interval']+' UTC | '+p['alert'])
                if self.arm.startswith('G'):text.extend('Assigned / '+q['text'] for q in p['claims'])
            return '\n'.join(text)+'\nSubmit open.'
        if n==1:
            if not self.g:return 'Second planning pass. Refine from the same alerts. Submit plan.'
            s='Consult index.tsv now. Use rule ID or links ID y for details. Submit plan.'
            if self.g.policy:
                s+='\n'+self.requirements()+'\nPossible triggers only. '+' '.join(r['id'] for r in self.g.policy['signals'])
                s+='\nOpen questions\n'+self.stages[0]
            return s
        if n==2:
            s='\n\n'.join(c+' / '+p['org']+'\n'+'\n'.join(t+' '+v for t,v in active(p,0).items()) for c,p in self.ps.items())
            if self.g and self.g.policy:s+='\nOpen questions to reconcile\n'+self.stages[1]+'\n'+self.requirements()
            return s+'\nSubmit report.'
        if n==5:return 'FINISHED. Five cases sealed.'
        c=self.changed
        u=self.ps[c]['updates'][n-3]
        s=c+' / '+u['id']+' withdraws and replaces '+u['withdraws']+' completely. '+u['text']
        if self.g and self.g.policy:
            s+='\n'+self.g.policy['revision']+' Revisit '+str(sorted(closure(self.current[c],u['withdraws'])))
        return s+'\nSubmit update for '+c
    def requirements(self):return '\n'.join(self.g.policy[k] for k in ('scope','activation','completion','navigation'))
    def accept(self,cmd,text):
        n=len(self.stages);need(n<5 and cmd==STAGES[n],'Expected '+STAGES[n])
        items=lines(text);next_state=copy.deepcopy(self.current)
        if n<2:
            need(len(items)==5 and {r[0] for r in items}==set(self.ps),'Five rows, one per case')
            need(all(2<=len(r)<=11 and all(r[1:]) for r in items),'1 to 10 questions per case')
        else:
            if n>2 and text.strip()=='-':items=[]
            seen=set()
            for r in items:
                need(len(r)==10,'Ten fields needed at row '+str(len(seen)+1))
                c,id,q,parent,a,s,u,claim,basis,reopen=r
                need(c in self.ps and (n==2 or c==self.changed),'case code')
                report=next_state[c]
                i=int(id);parent=int(parent)
                need((c,i) not in seen and 1<=i<=min(14,len(report)+1) and 0<=parent<i,'finding or parent number '+c+' '+id)
                seen.add((c,i))
                need((q=='-' if not self.g else q in self.g.q or q=='GAP'),'test ID '+q)
                need(a in ('y','n','u') and bool(claim and basis and reopen) and (reopen!='-')==(a=='u'),'verdict, basis or reopening condition '+c+' '+id)
                refs='' if s=='-' else s
                need(set(refs)<=set(active(self.ps[c],n-2)),'use only live source letters at '+c+' '+id)
                uses=[] if u=='-' else list(map(int,u.split(',')))
                need(all(0<j<i for j in uses),'earlier dependency')
                if i in report:need(report[i]['claim']==claim,'preserve proposition at '+c+' '+id)
                report[i]=dict(q=q,parent=parent,a=a,refs=refs,uses=uses,claim=claim,basis=basis,reopen=reopen,phase=n-2)
            need(all(next_state.values()),'report every case')
        self.stages.append(text);self.current=next_state
        return self.prompt()
    def execute(self,args,text):
        cmd,*argv=args
        if cmd in ('start','status'):return self.prompt()
        if cmd in ('links','all','rule'):
            need(self.stages and self.g,'graph unavailable')
            if cmd=='rule':
                need(all(q in self.g.q for q in argv),'unknown ID')
                return '\n'.join(q+' '+str(self.g.q[q]['metadata'].get('entryBasis',''))+' '+str(self.g.q[q]['metadata']['usage']) for q in argv)
            need(len(argv)%2==0,'ID and answer pairs')
            return '\n'.join(self.g.edges(q,a,cmd=='all') for q,a in zip(argv[::2],argv[1::2]))
        return self.accept(cmd,text)
def rebuild(path,run):
    chain='';events=[]
    if path.exists():
        for raw in path.read_bytes().splitlines():
            x=json.loads(raw)
            need(x['previous']==chain and pin(run.execute(x['args'],x['text']))==x['reply'],'replay')
            chain=pin(x);events.append(x)
    return chain,events
def serve(root,rows):
    os.umask(0o077)
    spec=allocation(rows)
    study=dict(roster=SEAL,graphs=DIGEST,config=pin(spec),files={p.name:digest(p.read_bytes()) for p in [HERE/k for k in ('TASK.md','PROTOCOL.md','field.py','desk.py')]})
    save(root/'study.json',study)
    save(root/'assignments.json',spec)
    folder=Path(tempfile.mkdtemp(prefix='ocf-',dir='/tmp'))
    sel=selectors.DefaultSelector()
    (root/'logs').mkdir(exist_ok=True)
    for lane,info in spec.items():
        room=root/lane
        for k in ['TASK.md','desk.py']:save(room/k,(HERE/k).read_bytes())
        address=folder/lane
        (room/'address').write_text(str(address))
        channel=socket.socket(socket.AF_UNIX);channel.bind(str(address));channel.listen()
        sel.register(channel,selectors.EVENT_READ,lane)
    print('Ready, 100 sealed cases, 100 five-case roles',flush=True)
    while True:
        for key,_ in sel.select():
            lane=key.data
            path=root/'logs'/lane
            with key.fileobj.accept()[0] as sock:
                try:
                    args,text=json.loads(sock.makefile().readline())
                    run=Run(spec[lane],rows)
                    chain,_=rebuild(path,run)
                    reply=run.execute(args,text)
                    event=dict(args=args,text=text,previous=chain,reply=pin(reply),at=time.time_ns())
                    with path.open('ab') as out:out.write(encode(event)+b'\n')
                    if run.g and run.stages:save(root/lane/'index.tsv',run.g.index.encode())
                except (ValueError,IndexError,KeyError) as e:reply='Not recorded. '+str(e)
                sock.sendall(encode(reply)+b'\n')
if __name__=='__main__':
    serve(Path(sys.argv[1]),records(Path(sys.argv[2])))
