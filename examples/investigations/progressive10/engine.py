"""Deterministic, local evidence release and append-only compact navigation log."""
import hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
FILE=D.parent/'v10/shared/core.definition.json'
PIN='880d30c6331d29f84dab08dd1e278c830d4170881f960a1d8d31f246c63cc0f7'
if hashlib.sha256(FILE.read_bytes()).hexdigest()!=PIN:raise RuntimeError('Wrong Core graph')
G=json.loads(FILE.read_bytes())
short=lambda k:k.rsplit(':',1)[-1]
Q={short(q['id']):q for q in G['questions']}
E={(short(e['sourceQuestionId']),e['guardOutcome'][0],short(e['targetQuestionId'])):e for e in G['transitions']}
START=set(map(short,G['entryQuestionIds']))
RESUME={k for k in START if Q[k]['metadata'].get('resumePrerequisites')}
FRESH=START-RESUME
def sha(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def load(i):return json.loads((D/'cases'/f'P{i}.json').read_bytes())
def check(ok,why):
    if not ok:raise ValueError(why)
def refs(s):return [] if s=='-' else list(dict.fromkeys(s.split(',')))
def ids(s,n):
    values=[int(x) for x in refs(s)]
    check(all(0<x<=n for x in values),'Unknown visit')
    return values
def choices(k,a):
    return [f"{t} {Q[t]['prompt']} [{e['metadata']['leadBasis']}]" for (s,r,t),e in E.items() if (s,r)==(k,a)]
def start(case):
    return case['alert']+'\n\nClaims to assess\n'+'\n'.join(f'{i}. {c}' for i,c in enumerate(case['claims'],1))
class Desk:
    def __init__(self,case,arm):
        self.case=case
        self.arm=arm
        self.deck={r['id']:r for r in case['sources']}
        self.exhibits={'A':case['alert']}
        self.steps=[];self.requests=[];self.log=[];self.answers={};self.pending=None
        self.stage='before'
    def available(self):
        return {k:v['label'] for k,v in self.deck.items() if k not in self.exhibits and set(v['needs'])<=self.exhibits.keys()}
    def menu(self):
        return 'Available: '+(' | '.join(k+' '+v for k,v in self.available().items()) or 'no additional sources')
    def status(self):
        return json.dumps(dict(stage=self.stage,exhibits=self.exhibits,available=self.available(),pending=self.pending,steps=self.steps,reports=self.answers),ensure_ascii=False,indent=1)
    def run(self,args):
        if args==['status']:return self.status()
        check(self.stage!='done','Final already submitted')
        cmd,*p=args
        n=len(self.steps)
        if cmd=='ask':
            check(not self.pending and len(p)==4,'Finish current assessment first. Syntax: ask QID SOURCE FROM "proposition"')
            q,source,origin,claim=p
            check(q in Q or q=='GAP','Unknown QID. See index.tsv.')
            check(claim.strip(),'Name a proposition')
            check(source=='-' or source in self.available(),'Choose one available source or -')
            prior=origin.startswith('r')
            num=int(origin[1:] if prior else origin)
            check(0<=num<=n,'Invalid visit number')
            if prior:check(num and self.steps[num-1]['q']==q,'A reassessment must retain the same question ID')
            self.pending=dict(id=n+1,stage=self.stage,q=q,claim=claim,source=source,parent=0 if prior else num,
                              replaces=num if prior else 0,known=list(self.exhibits))
            self.requests.append(self.pending.copy())
            if source!='-':self.exhibits[source]=self.deck[source]['text']
            out=f'Visit {n+1}. '+(source+' '+self.exhibits[source] if source!='-' else 'Existing evidence only.')+'\n'+self.menu()
        elif cmd=='record':
            check(self.pending and len(p)in (4,5),'Syntax: record y|n|u A,B 1,2|- "evidence" ["reopen"]')
            a,ev,uses,basis,*gap=p
            check(a in ['y','n','u'] and basis.strip(),'Use y, n or u with evidence basis')
            check(a!='u'or(gap and gap[0].strip()),'State a separate reopening condition')
            evidence=refs(ev);deps=ids(uses,n)
            check(evidence and set(evidence)<=self.exhibits.keys(),'Use released evidence IDs separated by commas')
            row=dict(**self.pending,a=a,refs=evidence,uses=deps,basis=basis,reopen=gap[0]if gap else '')
            self.steps.append(row);self.pending=None
            out=f"Recorded {n+1} {row['q']} {a}. "+self.menu()
            if self.arm=='graph':
                available=choices(row['q'],a)
                out+='\nEligible outgoing leads (independent proof still required)\n'+('\n'.join(available)or'No direct continuation for this result.')
        elif cmd in ('checkpoint','final'):
            check(not self.pending and n>0 and len(p)==5,'Finish open visit then provide five verdict:visit arguments')
            check((cmd=='checkpoint')==(self.stage=='before'),'Wrong stage')
            answers=[]
            for item in p:
                a,via=item.split(':')
                used=ids(via,n)
                check(a in ('y','n','u')and(used or a=='u'),'Invalid verdict or visit')
                answers.append(dict(a=a,via=used))
            self.answers[self.stage]=answers
            if self.stage=='before':
                self.stage='after';self.exhibits['U']=self.case['update']
                out='Preliminary report sealed. New bulletin U: '+self.exhibits['U']+'\n'+self.menu()
            else:
                self.stage='done';out='Final sealed.'
        else:raise ValueError('Unknown command')
        prev=self.log[-1]['hash'] if self.log else sha([PIN,self.arm,self.case['id'],start(self.case),self.case['sources'][0]['label']])
        event=dict(seq=len(self.log)+1,command=args,response=sha(out),previous=prev)
        self.log.append(dict(**event,hash=sha(event)))
        return out
def rerun(case,arm,log):
    d=Desk(case,arm)
    for row in log:
        d.run(row['command'])
        check(d.log[-1]==row,'Mismatch in evidence or event order')
    return d
