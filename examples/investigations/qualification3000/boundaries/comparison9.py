"""Descriptive post hoc evidence test. No selection or scoring changes."""
from citation import *

def comparison(root):
    cases=authored(root)
    votes,_=reading(root,cases,False)
    counts=Counter()
    for k,p in cases.items():
        (_,a),(_,b)=votes[k]
        for j,q in enumerate(p['claims']):
            for t,gold in enumerate(q['key']):
                x,y=(r[j]['key'][t] for r in (a,b))
                if len({gold['answer'],x['answer'],y['answer']})>1:continue
                refs,A,B=[set(r['sources']) for r in (gold,x,y)]
                if refs&A&B:continue
                pair=A&B
                counts['all']+=1
                if not pair:
                    counts['readers differ']+=1
                    if any(set(m)<set(n) or set(n)<set(m) for m in A for n in B):
                        counts['nested']+=1
                    elif any(set(m)&set(n) for m in A for n in B):
                        counts['partial']+=1
                    else:counts['disjoint']+=1
                    continue
                direction={tag for x in refs for y in pair for tag in
                    (['reader subset'] if set(y)<set(x) else ['reader superset'] if set(x)<set(y) else [])}
                counts[next(iter(direction)) if len(direction)==1 else 'mixed or nonnested']+=1
    return dict(counts)

def aggregate(root,d):
    votes=setup(root,d,False)
    require(votes==read(d/'results.json'),'supplement changed')
    frame=read(d/'draw.json')
    require(len(frame)==75 and len({p['org'] for p in frame})==75,'event sample')
    require(all(set(p['small'])<set(p['large']) for p in frame),'not nested')
    sizes=dict(smaller=sum(len(p['small']) for p in frame),larger=sum(len(p['large']) for p in frame))
    return dict(**votes,sets=sizes,comparison=comparison(root))

def check():
    x=read(STUDY/'data/citations.json')
    v=Counter(x['counts'])
    m=Counter(x['comparison'])
    s=read(STUDY/'data/summary.json')['proof']
    require(s['verdict']-s['backed']==m['all']==m['readers differ']+m['reader subset']+m['reader superset']+m['mixed or nonnested'],'composition')
    require(m['readers differ']==m['nested']+m['partial']+m['disjoint'],'sets')
    cell={(i,j):v[f'matrix_{i}{j}'] for i in range(3) for j in range(3)}
    n=v['events']
    require(n==75==sum(cell.values())==sum(v['expected_'+q] for q in 'ynu'),'number')
    require(v['greater']==sum(c for (i,j),c in cell.items() if j>i) and
            v['equal']==sum(c for (i,j),c in cell.items() if j==i) and
            v['lower']==sum(c for (i,j),c in cell.items() if j<i),'direction')
    for index,k in enumerate(('small','large')):
        require(v[k+'_matches']==sum(c*t[index] for t,c in cell.items()),'matches')
        require(v[k+'_both']==sum(c for t,c in cell.items() if t[index]==2),'both')
        require(v[k+'_both']<=v[k+'_agree']<=sum(c for t,c in cell.items() if t[index]!=1),'agreement')
    require(v['both_both']==cell[2,2] and x['sets']['larger']>=x['sets']['smaller']+n,'comparison')
    print('verified evidence comparison',n,'paired examples')

if __name__=='__main__':
    if len(sys.argv)>1:
        result=aggregate(*map(Path,sys.argv[2:]))
        lock(STUDY/'data/citations.json',result,sys.argv[1]=='seal')
    check()
