"""Supplementary diagnostics. Never makes an eligibility decision."""
from dossiers import *
from panels6 import readings
from collections import defaultdict
from itertools import combinations
from counts import ratio

def table(c,levels):
    n=sum(c.values())
    observed=ratio(sum(c[x+x] for x in levels),n)
    expected=ratio(sum(sum(c[x+y] for y in levels)*sum(c[y+x] for y in levels) for x in levels),n*n)
    return dict(cells=dict(c),n=n,observed=observed,expected=expected,
                kappa=ratio(observed-expected,1-expected) if n else None)

def overlaps(holds):
    counts=Counter()
    for reasons in holds.values():
        for a,b in combinations(sorted(set(reasons)),2): counts[a+' + '+b]+=1
    return dict(pairs=counts,one=sum(len(v)==1 for v in holds.values()),several=sum(len(v)>1 for v in holds.values()),
                only=Counter(v[0] for v in holds.values() if len(v)==1))

def profile(root,s5):
    proposals=authored(root)
    votes=readings(root,proposals,False)
    coding=mappings(root)
    fixed,w=freeze(root)
    c=Counter()
    gaps=Counter()
    counts=Counter()
    joins=Counter()
    hist=Counter()
    pattern=Counter()
    claim=Counter()
    verdict=Counter()
    types=Counter()
    for k,a in fixed.items():
        m,n=coding[k]
        key=lambda i:'1' if i else '0'
        gaps[key(m['gap'])+key(n['gap'])]+=1
        misses=0
        for j,(x,y) in enumerate(zip(m['votes'],n['votes'])):
            c[key(x)+key(y)]+=1
            misses+=int(not x or x!=y)
        hist[str(misses)]+=1
        counts['strict_misses']+=misses
        indices={x for x,y in zip(m['votes'],n['votes']) if x==y and x}
        counts['distinct_credited_questions']+=len(indices)
        counts['strict_matches']+=len(a['issues'])-misses
        if k not in proposals:continue
        (x,r),(y,s)=votes[k]
        limit=len(a['issues'])
        counts['lists']+=2
        counts['complete_lists']+=int(x[:limit]=='a'*limit)+int(y[:limit]=='a'*limit)
        counts['both_complete']+=int(x[:limit]==y[:limit]=='a'*limit)
        for j,q in enumerate(proposals[k]['claims']):
            claim[x[j]+y[j]]+=1
            if j<limit:
                i,m2=m['votes'][j],n['votes'][j]
                row=('covered' if i==m2 and i else 'missed')+'_'+str(int(x[j]=='a')+int(y[j]=='a'))
                pattern[row]+=1
            for t,v in enumerate(q['key']):
                p,b=r[j]['key'][t],s[j]['key'][t]
                verdict[p['answer']+b['answer']]+=1
                combo=bool(set(p['sources'])&set(b['sources'])&set(v['sources']))
                same=v['answer']==p['answer']==b['answer']
                cat=('same' if same else 'different')+('_proof' if combo else '_no_proof')
                joins[cat]+=1
                types[v['answer']]+=1
    current=read(root/'held.json'); previous=read(s5/'held.json')
    for history,summary in [(current,BASE/'data/summary.json'),(previous,BASE.parent/'elicitation/data/intake.json')]:
        require(Counter(t for r in history.values() for t in r)==Counter(read(summary)['reasons']),'historical reasons')
    return dict(indicators=counts,mapper=table(c,'01'),gap=table(gaps,'01'),misses=hist,recognition=pattern,
                opening=table(claim,'ae'),answers=table(verdict,'ynu'),author=types,support=joins,
                current=overlaps(current),previous=overlaps(previous))

def check(data):
    v=read(data/'diagnostics.json')
    s=read(data/'summary.json')
    a=Counter(read(data/'counts.json')['frames']['all'])
    b=Counter(s['proof'])
    d=v['indicators']
    require(d['strict_matches']==a['matched'] and d['strict_misses']+a['matched']==a['questions'],'mapping')
    require(d['distinct_credited_questions']<=min(a['matched'],a['planned']),'free lists')
    require(sum(int(k)*q for k,q in v['misses'].items())==d['strict_misses'],'miss histogram')
    require(sum(v['misses'].values())==a['cases'] and v['misses'].get('0',0)==a['complete'],'all case histogram')
    require(sum(v['recognition'].values())==a['readable'] and sum(int(k[-1])*n for k,n in v['recognition'].items())==a['recognized'],'recognition')
    require(sum(v['support'].values())==sum(v['author'].values())==b['opportunities'],'support totals')
    require(v['support'].get('same_proof',0)==b['backed'] and b['backed']+v['support'].get('same_no_proof',0)==b['verdict'],'common evidence')
    for name,levels,expected in [('mapper','01',a['questions']),('gap','01',a['cases']),('opening','ae',b['objectives']),('answers','ynu',b['opportunities'])]:
        row=v[name]
        require(row['n']==expected and table(Counter(row['cells']),levels)==row,'agreement '+name)
    for tag,n in [('previous',53),('current',s['status']['new_holds'])]:
        line=v[tag]
        require(line['one']==sum(line['only'].values()) and n==line['one']+line['several'],'attrition')
    print('reconciled all diagnostic tables')

if __name__=='__main__':
    d=BASE/'data'
    if len(sys.argv)>1:lock(d/'diagnostics.json',profile(*map(Path,sys.argv[2:])),sys.argv[1]=='seal')
    check(d)
