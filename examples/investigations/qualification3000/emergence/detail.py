"""Aggregate-only supplementary checks. No changes to eligibility or the analysis plan."""
from decision import *
from counts import ratio
from itertools import combinations

def agreement(c,outcomes):
    n=sum(c.values())
    observed=ratio(sum(c[a+a] for a in outcomes),n)
    chance=ratio(sum(sum(c[a+b] for b in outcomes)*sum(c[b+a] for b in outcomes) for a in outcomes),n*n)
    return dict(cells=c,n=n,observed=observed,expected=chance,kappa=ratio(observed-chance,1-chance) if n else None)

def clocks(cases):
    positions=Counter()
    indices=defaultdict(list)
    for g in 'YZ':
        for lane,ids in roster(cases,g):
            for k in ids:
                seq=order(len(cases[k]['claims']),k,lane)
                indices[k].append(seq)
                positions['lists']+=1
                for i,j in enumerate(seq):
                    if cases[k]['claims'][j]['opening']=='e':
                        positions['later']+=1
                        positions['late_first']+=int(i==0)
                        positions['late_last']+=int(i==len(seq)-1)
                        positions['late_interior']+=int(0<i<len(seq)-1)
    positions['shared_order']=sum(v[0]==v[1] for v in indices.values())
    return positions

def detail(root):
    cases=authored(root)
    votes,_=reading(root,cases,False)
    trigger=inspect_material(root,cases,False)
    timing_cells=Counter()
    verdict_cells=Counter()
    generation=Counter()
    support=Counter()
    omissions=Counter()
    exclusion=Counter()
    joint=Counter()
    d=Counter()
    for reasons in read(root/'held.json').values():
        for a,b in combinations(sorted(reasons),2):joint[a+' + '+b]+=1
        if len(reasons)==1:exclusion[reasons[0]]+=1
    for k,(x,y) in mappings(root).items():
        pair=list(zip(x['votes'],y['votes']))
        hits={a for a,b in pair if a==b and a}
        d['credited_questions']+=len(hits)
        omissions[str(sum(not a or a!=b for a,b in pair))]+=1
        for a,b in pair:generation[str(int(bool(a)))+str(int(bool(b)))]+=1
    for k,p in cases.items():
        (x,r),(y,s)=votes[k]
        for j,q in enumerate(p['claims']):
            timing_cells[x[j]+y[j]]+=1
            d['reader_flags']+=int(r[j]['quality']=='flag')+int(s[j]['quality']=='flag')
            for t,v in enumerate(q['key']):
                a,b=r[j]['key'][t],s[j]['key'][t]
                verdict_cells[a['answer']+b['answer']]+=1
                same=a['answer']==b['answer']==v['answer']
                proof=bool(set(v['sources'])&set(a['sources'])&set(b['sources']))
                support[('same' if same else 'different')+('_proof' if proof else '_no_proof')]+=1
                d['author_'+v['answer']]+=1
    triggers=Counter()
    for k in trigger[0]:
        triggers[' + '.join(sorted(v[k]['status'] for v in trigger))]+=1
    return dict(mapper=agreement(generation,'01'),opening=agreement(timing_cells,'ae'),answers=agreement(verdict_cells,'ynu'),
                signals=triggers,support=support,misses=omissions,positions=clocks(cases),only=exclusion,overlap=joint,indicators=d)

def validate():
    d=STUDY/'data'
    s=read(d/'summary.json')
    a=read(d/'detail.json')
    p=Counter(s['proof'])
    t=Counter(read(d/'timing.json')['counts']['all'])
    c=Counter(read(d/'counts.json')['frames']['all'])
    x=Counter(a['positions'])
    require(x['later']==2*t['emerging']==x['late_first']+x['late_last']+x['late_interior'],'position check')
    require(x['lists']==2*p['packets'] and x['shared_order']<=p['packets'],'order')
    require(sum(a['only'].values())==s['multiplicity'].get('1',0),'single holds')
    require(sum(a['overlap'].values())==sum(int(k)*(int(k)-1)//2*n for k,n in s['multiplicity'].items()),'overlapping holds')
    require(sum(a['signals'].values())==t['emerging'] and a['signals'].get('new + new',0)==t['both_new'],'signal totals')
    require(sum(a['support'].values())==p['opportunities'] and a['support'].get('same_proof',0)==p['backed'],'proof')
    require(sum(a['misses'].values())==100 and sum(int(n)*v for n,v in a['misses'].items())==c['questions']-c['matched'],'missing totals')
    require(a['indicators']['credited_questions']<=min(c['matched'],c['planned']),'plans')
    for k,n,labels in [('opening',p['objectives'],'ae'),('mapper',c['questions'],'01'),('answers',p['opportunities'],'ynu')]:
        require(a[k]['n']==n and a[k]==agreement(Counter(a[k]['cells']),labels),'agreement')
    print('verified reader, support, position, trigger and exclusion counts')

if __name__=='__main__':
    if len(sys.argv)>1: lock(STUDY/'data/detail.json',detail(Path(sys.argv[2])),sys.argv[1]=='seal')
    validate()
