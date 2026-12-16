"""Compare the unchanged draft.11 baseline with matched neutral on the original case rows."""
from compare import *

def history(archives):
    sources=[('field','001-100','rows'),('expansion','101-125','cases'),('retrieval','126-150','scores'),
             ('stopping','151-175','scores'),('opening','176-200','scores')]
    cases={};held=set();receipts=[]
    for i,(folder,name,label) in enumerate(sources[:len(archives)]):
        public=load(HERE.parent/folder/'data'/(name+'.json'))
        private=load(archives[i]/'scores'/(name+'.json'))
        subset={int(n):v for n,v in private[label].items()}
        if i:
            need(pin(private)==public['receipt'],'receipt')
            held.update(private['held'])
        else:
            need(pin(subset)==public['raw'] and pin(private['receipts'])==public['receipts'],'first rows')
            old=load(archives[1]/'origin-ledger.json')
            need(pin(old)=='213ab82eb07addcb9a771cc7ffcf8f98885150111a2c7fd7ea58a559d4460941','origin decision')
            held.update(int(n) for n,w in old['original'].items() if w['earlier'] or w['implicated'])
            need(len(held)==23,'first holds')
        receipts.append(pin(private))
        lo,hi=map(int,name.split('-'))
        need(set(subset)==set(range(lo,hi+1)) and not cases.keys()&subset.keys(),'event range')
        for a in ['11','N','G11']:
            for field in ('second','opening_due','due','correct','supported','complete_supported','assessments'):
                need(sum(v[a]['counts'][field] for v in subset.values())==public['arms'][a]['counts'][field],'prior tallies')
        cases.update(subset)
    return cases,held,receipts

def summarize_set(cases):
    totals={};paired={}
    for a in ('11','N','G11'):
        c=Counter()
        for v in cases.values():c.update(v[a]['counts'])
        totals[a]=c
    for field in ('change','second','supported','correct','complete_supported'):
        delta={n:round(value(v['11'],field)-value(v['N'],field),12) for n,v in cases.items()}
        paired[field]=dict(average_pp=round(100*sum(delta.values())/len(delta),3),
            higher=sum(v>0 for v in delta.values()),equal=sum(v==0 for v in delta.values()),lower=sum(v<0 for v in delta.values()),
            case_interval=interval(delta,{n:n for n in delta}),session_interval=interval(delta,{n:(n+4)//5 for n in delta}))
    return dict(counts=totals,paired=paired)

def summary(archives):
    cases,held,receipts=history(archives)
    d=load(HERE/'data/176-200.json')
    need(len(cases)==200 and len(cases)-len(held)==d['counts']['development'],'hold reconciliation')
    result=dict(full=summarize_set(cases),held=summarize_set({n:v for n,v in cases.items() if n in held}),
                eligible=summarize_set({n:v for n,v in cases.items() if n not in held}),receipts=receipts)
    save(HERE/'data/baseline-200.json',result)
    return result
if __name__=='__main__':
    os.umask(0o077)
    print(summary(list(map(Path,sys.argv[1:])))['full']['paired'])
