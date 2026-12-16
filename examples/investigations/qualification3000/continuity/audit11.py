"""Additional blinded comparisons. Preserve overall scores and every withheld case."""
from frozen import *
from delta import screen
from score11 import state
import public11,carry11,detail9,chronology,followup9,corrections,derive
from collections import defaultdict
from scores import align
import json,subprocess

DATA=HERE/'data'
detail9.STUDY=HERE
def plain(obj):return json.loads(json.dumps(obj))

def balance(root,args):
    first,prior=carry11.history(*args)[4:]
    drop=set(read(root/'reopen.json'))
    new=read(root/'provisional.json')
    reserve=[v for k,v in prior.items() if k not in drop]+list(new.values())
    x=corrections.validate(dict(proposed=corrections.exposure(read(root/'proposals.json').values()),
        incoming=corrections.exposure(new.values()),reserve=corrections.exposure(reserve),first=corrections.exposure(first.values())))
    return x

def extra(root):
    edited,disputed,panels=screen(root,False)
    final=read(root/'scope-final.json')
    plans=read(root/'plans-W.json')['W']
    later=read(root/'new-plans.json')
    votes=read(root/'mappings.json')
    pass_ids=set(read(root/'provisional.json'))
    held=read(root/'held.json')
    names=read(root/'names.json')
    require(not set(names['held'])&pass_ids,'name hold')
    overlap=read(root/'overlap.json')
    raw=set(overlap['original_held'])
    initial_drop=set(overlap['original_reopened'])
    reopened=set(read(root/'reopen.json'))
    rejected=read(root/'shape-check.json')
    raw.update(rejected['held'])
    initial_drop.update(rejected['reopened'])
    require(reopened<=initial_drop and not pass_ids&disputed,'adjudication')
    missed={k for k,h in held.items() if h==['late_nomination_concern']}
    kept=pass_ids-raw
    flows=dict(initial_provisional=len(kept),initial_reopened=len(initial_drop),
           initial_net=len(kept)-len(initial_drop),resolved_more=len(pass_ids&raw),
           prior_restored=len(initial_drop-reopened),late_review_only=len(missed),
           without_extra_hold=len(pass_ids|missed))
    blocks=defaultdict(Counter)
    for k in final:
        n=len(final[k]['issues'])
        c=align(n,votes[k],len(plans[k]),len(later[k]))
        c['kept']=int(k in pass_ids)
        c['lower']=int(c['opened']*2<n)
        c['lower_kept']=int(c['lower'] and c['kept'])
        for group in ['edited' if k in edited else 'unaffected','concern' if k in disputed else 'unflagged',
                      'raw_hold' if k in raw else 'raw_clear','survived' if k in pass_ids else 'did_not']:
            blocks[group].update(c)
    q=read(root/'plans-PQ.json')['Q']
    current={}
    for lane,items in batch.roster(q,'Q'):current.update(batch.plans(root/lane))
    changed=Counter()
    for k in edited:
        shared=set(q[k])&set(current[k])
        changed.update(changed=1,original=len(q[k]),final=len(current[k]),exact_common=len(shared),
                both_concern=int(all(v[k]['label']!='clear' for v in panels)))
    changed.update(concerns=len(disputed),given=1165,submitted=1176)
    return plain(dict(blocks=blocks,flows=flows,delta=changed,panels=[Counter(v['label'] for v in p.values()) for p in panels],
                 timing=followup9.timing_sensitivity(root)))

def chronology11(root):
    result=chronology.audit(root)
    def time(p):return p.stat().st_mtime_ns
    def seq(key,first,second,n,m):
        a=list(root.glob(first));b=list(root.glob(second))
        require(len(a)==n and len(b)==m and max(map(time,a))<min(map(time,b)),key)
        result[key]=n*m
    seq('scope before extra check','scope-final.json','G?/delta.txt',1,2)
    seq('frozen proposals before assignment','plans-PQ.json','S?/prompts.txt',1,5)
    seq('frozen scope before exhibits','scope-final.json','?/records.txt',1,10)
    seq('both lineage decisions before pair review','I?/decisions.txt','X?/pairs.out',2,2)
    seq('independent inquiry plans before records','W?/plans.txt','?/records.txt',5,10)
    seq('supplement before keys','L?/supplement.txt','?/keys.txt',5,10)
    seq('references before adjudications','[YZ]?/review.txt','[JK]?/rulings.txt',10,6)
    edits=sorted(x.parent.name for x in root.glob('[PQ]?/plans.txt') if time(x)>time(root/'plans-PQ.json'))
    require(edits==['Q4','Q5'],'unexpected late edits')
    return result

def audit():
    derive.generate()
    public11.verify(DATA)
    detail9.validate()
    get=lambda n:read(DATA/(n+'.json'))
    x=get('extra')
    b=x['blocks'];a=x['delta']
    require(b['edited']['cases']==a['changed']==17 and b['unaffected']['cases']==83 and
            b['concern']['cases']==a['concerns']==9 and b['concern']['kept']==0,'nomination groups')
    require(a['given']-a['original']+a['final']==a['submitted'],'nomination counts')
    total=Counter(get('discovery')['frames']['all'])
    for p,q in [('edited','unaffected'),('unflagged','concern'),('raw_clear','raw_hold'),('survived','did_not')]:
        merged=Counter(b[p])+Counter(b[q])
        require(all(merged[k]==v for k,v in total.items()),'strata')
    t=sum((Counter(v) for v in x['timing'].values()),Counter())
    for v in x['timing'].values():require(v['n']==v['anticipated']+v['discovered']+v['missing'],'timing')
    require(all(t[a]==total[c] for a,c in [('n','late'),('anticipated','anticipated'),('discovered','discovered'),('missing','late_missing')]),'sensitivity')
    summary=get('summary');st=summary['status']
    carry=get('carry');v=x['flows'];q=Counter(summary['boundary'])
    require(q['cleared']+q['retained_warning']==q['total']==q['peer']+q['past'] and q['cleared']<=q['joint_distinct'],'pair accounting')
    require(v['initial_net']==v['initial_provisional']-v['initial_reopened'] and
            st['provisional']==v['initial_provisional']+v['resolved_more'] and
            st['reopened']==v['initial_reopened']-v['prior_restored'] and
            st['provisional']+v['late_review_only']==v['without_extra_hold'],'screen effects')
    require(carry['reserve']['n']==85+v['initial_net']+v['resolved_more']+v['prior_restored']==500-st['remaining'],'carry')
    require(carry['first']['n']==100 and carry['first_commitment']==read(PREV/'data/carry.json')['first_commitment'],'first freeze')
    require(all(val==100+carry['reserve']['n'] for val in carry['aliases'].values()),'shared keys')
    corrections.validate(get('corrections'))
    for group in ('first','incoming','reserve'):
        v=get('corrections')[group]
        require(v['cases']==carry[group]['n'] and 2*sum(carry[group]['issues'].values())==v['due'],'reference totals')
    print('verified reference groups, timing, correction alternatives and reserve reconciliation')

def complete(root,args,issue):
    result=state(root,args,issue)
    for n,v in result.items():lock(DATA/(n+'.json'),v,issue)
    for name,value in [('carry',carry11.verify(root,args)),('detail',detail9.detail(root)),('corrections',balance(root,args)),('extra',extra(root))]:
        lock(DATA/(name+'.json'),plain(value),issue)
    out=subprocess.check_output(['node',str(HERE/'recount11.mjs'),str(root),str(DATA)])
    lock(DATA/'recount.json',json.loads(out),issue)
    audit()
    print({k:v for k,v in result['summary']['status'].items() if k!='commitments'})

if __name__=='__main__':
    os.umask(0o077)
    if len(sys.argv)==1:audit()
    else:
        root,*args=map(Path,sys.argv[2:])
        issue=sys.argv[1]=='seal'
        lock(DATA/'order.json',chronology11(root),issue)
        complete(root,args,issue)
