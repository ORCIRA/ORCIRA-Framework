"""Paired, complete-list and cluster summaries. No private inputs required for arithmetic."""
from collections import Counter
from statistics import mean
from random import Random

def div(x,d):
    return x/d if d else None

def rate(s,k):
    return div(s[k],2*s['issues'])

def estimate(s):
    d=s['issues']
    return {**{k:rate(s,k) for k in ['free','recognition','liberal']},
        'delta_pp':div(100*(s['recognition']-s['free']),2*d),
        'both':div(s['both'],d),'either':div(s['either'],d),'neither':div(d-s['either'],d),
        'lists_complete':div(s['full_lists'],s['lists']),'recognition_complete':div(s['full_recognition'],s['lists']),
        'equal_case_free':div(s['event_free_sum'],s['measured_cases']),
        'equal_case_recognition':div(s['event_recognition_sum'],s['measured_cases']),
        'equal_case_delta_pp':div(100*(s['event_recognition_sum']-s['event_free_sum']),s['measured_cases'])}

def intervals(blocks):
    require(len(blocks)==8,'author blocks')
    rng=Random(153082)
    values=tuple(blocks.values())
    counts=[(v['issues'],v['free'],v['recognition']) for v in values]
    def scores(items):
        a,b,c=map(sum,zip(*items))
        require(a>0,'empty author sample')
        return (b/(2*a),c/(2*a),100*(c-b)/(2*a))
    leave=[scores(counts[:i]+counts[i+1:]) for i in range(8)]
    draws=[scores([counts[rng.randrange(8)] for _ in range(8)]) for _ in range(10000)]
    result={}
    for j,k in enumerate(['free','recognition','delta_pp']):
        observed=[scores([v])[j] for v in counts]
        ranked=sorted(t[j] for t in draws)
        omitted=[t[j] for t in leave]
        result[k]=dict(equal_block=mean(observed),low_block=min(observed),high_block=max(observed),
            omit_span=[min(omitted),max(omitted)],resample=[ranked[249],ranked[9749]])
    return result

def require(ok,why):
    if not ok: raise ValueError(why)

def validate(s):
    s=Counter(s)
    d=s['issues']
    require(0<=s['both']<=s['either']<=d and s['free']==s['both']+s['either'],'nominations')
    require(0<=s['free']<=s['liberal']<=2*d and 0<=s['recognition']<=2*d,'ranges')
    require(s['lists']==2*s['measured_cases'] and all(0<=s[k]<=s['lists'] for k in ['full_lists','full_recognition']),'list count')
    require(s['full_lists']<=s['free'] and s['full_recognition']<=s['recognition'],'empty complete')
    require(0<=s['event_free_sum']<=s['measured_cases'] and 0<=s['event_recognition_sum']<=s['measured_cases'],'case means')
    require(s['both_positive']+s['one_positive']+s['both_zero']==2*d,'mapper totals')
    require(s['both_positive']>=s['free'] and s['liberal']==s['both_positive']+s['one_positive'],'mapper sensitivity')

def calculate(data):
    frames=data['frames']
    blocks=data['blocks']
    for s in [*frames.values(),*blocks.values()]: validate(s)
    primary=Counter(frames['author'])
    for k in set(primary)|set().union(*blocks.values()):
        require(abs(sum(v.get(k,0) for v in blocks.values())-primary[k])<1e-8,'block sums '+k)
    for a,b in [('stable_text','late_text'),('retained','held'),('clear_identity','identity_hold')]:
        for k,v in primary.items():
            require(abs(frames[a].get(k,0)+frames[b].get(k,0)-v)<1e-8,'subgroup sums')
    return dict(frames={k:estimate(Counter(s)) for k,s in frames.items()},
        intervals=intervals({k:Counter(v) for k,v in blocks.items()}),
        positive_jaccard=div(primary['both_positive'],primary['liberal']),
        exact_index_agreement=div(primary['both_zero']+primary['free'],2*primary['issues']))
