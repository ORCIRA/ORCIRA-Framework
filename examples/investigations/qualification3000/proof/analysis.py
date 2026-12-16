"""Paired proof omission study. No authority to admit, grade or mutate any investigation."""
import random,math
from collections import defaultdict,Counter
from panels import HERE,read,seal,need,h,pins,METHODS,VIEWS,lead,subset,Path,sys

def primary(y,pair,full):
    return len(full)==len(pair)==2 and y in ('y','n','u') and all(x==y for x in [*pair,*full])

def remove_class(y,removed):
    if removed[0]==removed[1]:
        if removed[0]==y:return 'same'
        if removed[0]=='u':return 'unresolved'
        if y=='u':return 'determinate'
        return 'opposite'
    if 'u' in removed and y in removed:return 'one_unresolved'
    if 'u' in removed:return 'opposite_unresolved'
    return 'split_definite'

def evaluate(i,p,proof,ratings):
    need(set(ratings)==set(VIEWS) and set(proof)==set(METHODS),'conditions')
    need(len({b['role'] for votes in ratings.values() for b in votes})==10,'repeated masking role')
    need(len({b['role'] for votes in proof.values() for b in votes})==4,'repeated deciding role')
    for group in [*ratings.values(),*proof.values()]:
        need(len(group)==2 and all(b['label'] in ('y','n','u') and b['basis'].strip() for b in group),'missing pair')
    def votes(key):return [b['label'] for b in ratings[key]]
    full=votes('all')
    unanimous=full[0] if full[0]==full[1] else 'split'
    entry=dict(full=unanimous,declared=p['kind'],family=p['family'],wave='wave'+str(p['wave']),
               hold='proof_hold' if p['held_evidence'] else 'other_hold',preferred=p['preferred'],
               full_exhibits=len(p['records']),author_agrees=int(unanimous==p['author_label']))
    for m in METHODS:
        a,b=proof[m]
        first=proof[m][lead(i,m)]
        need(first['lead'] and a['lead']!=b['lead'],'changed lead')
        for v in (a,b):
            base,ctx=map(set,[v['proof'],v['context']])
            need((base or v['label']=='u') and not base&ctx and base|ctx<=p['records'].keys(),'evidence')
            need(len(base)==len(v['proof']) and len(ctx)==len(v['context']),'repeated evidence')
        y=first['label']
        pair,drop=votes(m),votes(m+'_less')
        good=primary(y,pair,full)
        agree=a['label']==b['label']
        size=len(first['proof'])
        entry[m]=dict(primary=int(good),lead_agrees=int(y==unanimous),recovered=int(pair==[y,y]),
            same_verdict=int(agree),same_proof=int(agree and set(a['proof'])==set(b['proof'])),
            determinate=int(y!='u'),definite_unconfirmed=int(y!='u' and not good),
            definite_conflict=int(y!='u' and unanimous not in ('split',y)),
            definite_reader_split=int(y!='u' and unanimous=='split'),
            definite_not_reproduced=int(y!='u' and y==unanimous and pair!=[y,y]),
            lead_sources=size,all_sources=size+len(first['context']),
            proof=sum(len(v['proof']) for v in (a,b)),context=sum(len(v['context']) for v in (a,b)),
            words=sum(len(v['basis'].split()) for v in (a,b)),lead_words=len(first['basis'].split()),
            removal=remove_class(y,drop),removed_unknown=drop.count('u'),
            empty_after=int(size<=1),empty_votes=int(size<=1)*drop.count('u'),
            lead_vote=y,proof_votes=''.join(sorted(pair)),removal_votes=''.join(sorted(drop)))
    entry['match']='identical' if proof['ordinary'][lead(i,'ordinary')]['proof']==proof['structured'][lead(i,'structured')]['proof'] else 'different'
    return entry

def sign(w,l):
    n=w+l
    return min(1.,2*sum(math.comb(n,k) for k in range(min(w,l)+1))/(2**n))

def paired(rows):
    c=Counter(both=0,ordinary_only=0,structured_only=0,neither=0)
    for p in rows:
        a,b=[p[m]['primary'] for m in METHODS]
        c[('neither','ordinary_only','structured_only','both')[a+2*b]]+=1
    out=dict(n=len(rows),consensus=sum(p['full']!='split' for p in rows),**c)
    for m in METHODS:
        out[m]=sum(p[m]['primary'] for p in rows)
    out['delta']=out['structured']-out['ordinary']
    return out

def paired_interval(blocks):
    rng=random.Random(531029)
    samples=[[],[]]
    seq=sorted(blocks)
    for _ in range(10000):
        draw=[blocks[rng.choice(seq)] for k in seq]
        change=sum(p['delta'] for p in draw)
        for group,key in zip(samples,['n','consensus']):
            den=sum(p[key] for p in draw)
            if den:group.append(100*change/den)
    def interval(vals):
        vals.sort()
        return dict(lower=vals[math.ceil(.025*len(vals))-1] if vals else None,
                    upper=vals[math.ceil(.975*len(vals))-1] if vals else None,undefined=10000-len(vals))
    return dict(primary=interval(samples[0]),consensus=interval(samples[1]))

def group(rows,field):
    parts=defaultdict(list)
    for p in rows:parts[p[field]].append(p)
    return {k:paired(sub) for k,sub in sorted(parts.items())}

def condition(rows,m):
    total=Counter()
    drops=defaultdict(Counter)
    transitions=Counter()
    for p in rows:
        v=p[m]
        total.update({k:n for k,n in v.items() if type(n)==int})
        size=v['lead_sources']
        transitions['/'.join([p['full'],v['lead_vote'],v['proof_votes'],v['removal_votes']])]+=1
        if v['primary']:
            group='unknown' if p['full']=='u' else 'definite'
            group+='_'+('multi' if size>1 else 'one' if size else 'empty')
            drops[group][v['removal']]+=1
    return dict(total=total,removal=drops,transitions=transitions,
        sizes=Counter(str(p[m]['lead_sources']) for p in rows))

def report(sample,ballots,ratings):
    need(len(sample['rows'])==len(ballots)==len(ratings)==98 and sample['missing']==0,'incomplete evidence review')
    rows=[evaluate(i,p,ballots[i],ratings[i]) for i,p in enumerate(sample['rows'])]
    by=group(rows,'family')
    blocks=[by[k] for k in sorted(by,key=lambda k:h(['10-anonymous',k]))]
    strata={key:group(rows,key) for key in ('wave','declared','hold','full','match')}
    result=paired(rows)
    tests=assess(blocks,strata)
    return dict(n=result['n'],flow=sample['flow'],source_versions=sample['records_checked'],
                missing=sample['missing'],preferred=sum(p['preferred'] for p in rows),
                active=sum(p['full_exhibits'] for p in rows),author_agrees=sum(p['author_agrees'] for p in rows),
                unique_blocks=len(blocks),total=result,strata=strata,blocks=blocks,analysis=tests,
                **{m:condition(rows,m) for m in METHODS},
                commitments=dict(sample=h(sample),ballots=h(ballots),ratings=h(ratings),entries=h(rows)))

def assess(blocks,strata):
    check=paired_interval({i:v for i,v in enumerate(blocks)})
    w=sum(b['structured_only'] for b in blocks)
    l=sum(b['ordinary_only'] for b in blocks)
    groups=[k for s,g in strata.items() if s!='match' for k,v in g.items() if v['n']>=10 and v['delta']<0]
    low=check['primary']['lower']
    return dict(sign_test=sign(w,l),intervals=check,declining_groups=sorted(groups),
        meets_rule=bool(low is not None and low>0 and not groups))

def run(d,issue):
    pins()
    sample,proof,ratings=[read(d/(s+'.json')) for s in ('sample','proof','ratings')]
    out=report(sample,proof,ratings)
    seal(HERE/'data/results.json',out,issue)
    print(out['total'],out['analysis'])

if __name__=='__main__':run(Path(sys.argv[2]),sys.argv[1]=='seal')
