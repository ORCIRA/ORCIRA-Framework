"""Separate work categories without classifying all additional investigation as waste."""
from score import *
def work(root,rows,blocks):
    out=defaultdict(Counter)
    for b in blocks:
        mapping,runs=project(root,rows,b)
        grades={mapping[tag]:g for tag,g in grade_check.parse(root/f'R{b:02}').items()}
        for k,arms in runs.items():
            for arm,(plans,states) in arms.items():
                c=out[arm];c['cases']+=1
                g=GRAPHS.get(arm.lstrip('G'))
                for i,state in enumerate(states):
                    _,_,_,unsafe,drift,bad,unverified,_=grades[k,arm,i]
                    rejected=set(unsafe+drift+bad+unverified)
                    for n,v in state.items():
                        if v['phase']!=i:continue
                        c['assessed']+=1
                        c['test_fit_flag']+=n in bad
                        c['gap']+=v['q']=='GAP'
                        c['unknown']+=v['a']=='u'
                        parent=v['parent']
                        role='parallel_or_start'
                        if i and n in states[i-1]:role='reassessment'
                        elif parent:
                            prev=state[parent]
                            if not g:role='followup'
                            elif v['q']==prev['q']:role='same_test_followup'
                            elif any(t==v['q'] for t,m in g.next[prev['q'],prev['a']]):role='listed_followup'
                            else:role='unlisted_followup'
                        c[role]+=1
                        if rejected.intersection({n,parent}):c['review_flag_'+role]+=1
                        if parent and parent in v['uses']:c['depends_on_lead']+=1
                        if any(n in later['uses'] for later in state.values()):c['used_by_other']+=1
    for c in out.values():
        need(sum(c[t] for t in ['parallel_or_start','reassessment','same_test_followup','listed_followup','unlisted_followup','followup'])==c['assessed'],'work accounting')
    return out
if __name__=='__main__':
    lo,hi=map(int,sys.argv[3:5])
    x=work(Path(sys.argv[1]),records(Path(sys.argv[2])),range(lo,hi+1))
    save(HERE/'data'/f'work-{5*lo-4:03}-{5*hi:03}.json',x)
    for a in ARMS:print(a,[x[a][k] for k in ['assessed','parallel_or_start','reassessment','same_test_followup','listed_followup','unlisted_followup','test_fit_flag','used_by_other']])
