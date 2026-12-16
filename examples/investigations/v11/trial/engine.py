"""One local, deterministic report desk per investigation, with three immutable phases."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from dependencies import Evidence, require
PIN='8bfef45a2e0e7ac218dc01e9377925aa5d46a197c8f1d9b94690c9ebe0146003'
RAW=(HERE.parent/'shared/core.definition.json').read_bytes()
require(sha256(RAW).hexdigest()==PIN,'Wrong graph')
GRAPH=json.loads(RAW)
short=lambda x:x.rsplit(':',1)[-1]
Q={short(q['id']):q for q in GRAPH['questions']}
E={(short(e['sourceQuestionId']),e['guardOutcome'][0],short(e['targetQuestionId'])):e['metadata'] for e in GRAPH['transitions']}
ENTRY={short(k) for k in GRAPH['entryQuestionIds']}
def compact(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(x):
    return sha256(compact(x).encode()).hexdigest()
def case(i):
    return json.loads((HERE/'cases'/f'P{i}.json').read_bytes())
def check(c):
    require(len(c['claims'])==5 and set(c['sources'])==set('BCDEF'),'case shape')
    active=set(c['sources'])
    require(len(c['key'])==3 and len(c['corrections'])==2,'phases')
    changes=[]
    for phase,key in enumerate(c['key']):
        require(len(key)==5,'key length')
        if phase:
            change=c['corrections'][phase-1]
            require(change['id']=='UV'[phase-1] and len(change['withdraws'])==1 and
                    set(change['withdraws'])<=active&set('BCDEF'),'update scope')
            active-=set(change['withdraws'])
            active.add(change['id'])
            changes.append(sum(x[0]!=y[0] for x,y in zip(c['key'][phase-1],key)))
        for a,*refs in key:
            require(a in ('y','u','n') and refs and set(refs)<=active, 'Invalid key '+str(key))
    require(min(changes)>=1 and max(changes)>=2,'Insufficient changes')
    require(any(all(row[0]=='u' for row in claim) for claim in zip(*c['key'])),'No enduring unknown')


def route(s,a,t,m):
    return f"{s} {a} → {t} {Q[t]['prompt']} {m['leadBasis']} {m['guidance']}"
def split(v):
    return [] if v=='-' else v.split(',')
def intro(c,arm):
    prompt=c['alert']
    if arm=='guided':
        prompt+='\n\nAssigned claims in report order\n'+'\n'.join(f'{j}. {v}' for j,v in enumerate(c['claims'],1))
    return prompt+'\n'


class Desk:
    def __init__(self,c,arm):
        check(c)
        self.c,self.arm=c,arm
        self.ledger=Evidence()
        self.plan=[]
        self.requests=[]
        self.reports=[]
        self.corrections=[]
        self.log=[]

    def menu(self):
        return 'Available '+ ' | '.join(k+' '+v['label'] for k,v in self.c['sources'].items()
                             if k not in self.ledger.active and k not in self.ledger.retired)
    def run(self,argv):
        cmd,*p=argv
        phase=len(self.reports)
        ev=self.ledger
        n=len(ev.steps)
        if cmd=='status':
            return compact(dict(phase=phase,plan=self.plan,active=ev.active,stale=sorted(ev.stale),steps=ev.steps,
                                reports=self.reports,available=self.menu() if self.plan else 'Plan first'))
        require(phase<3,'Final sealed')
        require(all(x.strip() for x in p),'Empty argument')
        require(self.plan or cmd=='plan','Record your opening questions first')
        if cmd=='plan':
            require(p and not self.plan,'Plan already sealed or empty')
            self.plan=p
            out='Opening questions sealed. See index.tsv and criteria.json. '+self.menu()
        elif cmd=='ask':
            require(len(p)==3,'ask QID SOURCE "question"')
            q,k,question=p
            require(q in Q or q=='GAP','Unknown test')
            require(k in self.c['sources'],'Unknown source')
            ev.add(k,self.c['sources'][k]['text'])
            self.requests.append(dict(phase=phase,q=q,source=k,question=question,at=n))
            out=k+' '+ev.active[k]+'\n'+self.menu()
        elif cmd=='find':
            require(len(p) in (7,8),'find QID y|n|u REFS USES FROM "claim" "basis" ["reopen"]')
            q,a,refs,uses,origin,claim,basis,*gap=p
            require(q in Q or q=='GAP','Unknown test')
            require(a in ('y','n','u') and (a!='u' or gap),'Unknown requires a reopening condition')
            replaces=int(origin[1:]) if origin.startswith('r') else 0
            require(not origin.startswith('r') or replaces>0,'Bad revisit')
            parent=0 if replaces else int(origin)
            step=dict(id=n+1,phase=phase,q=q,a=a,claim=claim,basis=basis,reopen=gap[0] if gap else '',
                      parent=parent,replaces=replaces,refs=split(refs),uses=list(map(int,split(uses))))
            stale=ev.record(step)
            out=f'Visit {n+1} recorded. Newly stale {stale}.'
            if parent and (ev.steps[parent-1]['q'],ev.steps[parent-1]['a'],q) not in E:
                out+=' Declared lead unlisted. No graph link credited.'
            if not parent and not replaces and q not in ENTRY and q!='GAP':
                out+=' Outside listed entry points.'
            out+='\n'+'\n'.join(route(s,b,t,m) for (s,b,t),m in E.items() if (s,b)==(q,a))
        elif cmd=='report':
            ids=list(map(int,p))
            require(len(ids)==len(set(ids)) and (self.arm!='guided' or len(ids)==5),'Use distinct visit IDs in report order')
            ev.report(ids)
            self.reports.append(dict(ids=ids,end=n,active=sorted(ev.active),stale=sorted(ev.stale)))
            if phase==2:
                out='Final sealed.'
            else:
                u=self.c['corrections'][phase]
                affected=ev.correct(u['id'],u['text'],u['withdraws'])
                self.corrections.append(affected)
                out=f"Report sealed. {u['id']} replaces {','.join(u['withdraws'])} completely. {u['text']}\nRecheck {affected}. Current visits {sorted(ev.live())}. "+self.menu()
        else:
            raise ValueError('Unknown command')
        previous=self.log[-1]['hash'] if self.log else digest([PIN,self.c['id'],self.arm,intro(self.c,self.arm)])
        event=dict(command=argv,reply=digest(out),previous=previous)
        self.log.append(dict(**event,hash=digest(event)))
        return out


def replay(c,arm,log,complete=True):
    d=Desk(c,arm)
    for r in log:
        d.run(r['command'])
        require(d.log[-1]==r,'Record mismatch')
    require(not complete or len(d.reports)==3,'Incomplete run')
    return d
