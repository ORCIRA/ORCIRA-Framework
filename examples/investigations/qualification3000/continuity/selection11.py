"""Screen retention without using graph, performance data or alternative admission rules."""
from audit11 import DATA,read,require,lock,align,Path,sys,os
from score11 import alerts,commit
from collections import Counter
from random import Random

FEATURES=('later','unknown','flip','twice','lower')
def classify(claims,lower):
    answers=[tuple(k['answer'] for k in q['key']) for q in claims]
    require(answers and all(len(a)==3 and set(a)<={'y','n','u'} for a in answers),'phases')
    return dict(later=any(q['opening']=='e' for q in claims),
        unknown=any('u' in a for a in answers),
        flip=any({x,y}=={'y','n'} for a in answers for x,y in zip(a,a[1:])),
        twice=any(a!=b and b!=c for a,b,c in answers),lower=lower)

def create(root):
    proposal=read(root/'proposals.json')
    retained=set(read(root/'provisional.json'))
    material=alerts(root)
    plans=read(root/'plans-W.json')['W']
    later=read(root/'new-plans.json')
    votes=read(root/'mappings.json')
    blocks={}
    for k,p in proposal.items():
        n=sum(q['opening']=='a' for q in p['claims'])
        c=align(n,votes[k],len(plans[k]),len(later[k]))
        features=classify(p['claims'],2*c['opened']<n)
        bucket=blocks.setdefault(material[k].split('|')[1][0],Counter())
        bucket.update(n=1,retained=int(k in retained))
        for name,flag in features.items():
            bucket[name]+=int(flag)
            bucket[name+'_kept']+=int(flag and k in retained)
    return [dict(blocks[k]) for k in sorted(blocks,key=lambda name:commit(['11-block',name]))]

def contrast(n,k,m,h):
    require(0<=h<=m<=n and 0<=k-h<=n-m,'split')
    return 100*(h/m-(k-h)/(n-m)) if 0<m<n else None

def calculate(blocks):
    require(len(blocks)==10 and all(row['n']==10 and all(type(v)==int for v in row.values()) for row in blocks),'blocks')
    rng=Random(531029)
    sampling=[tuple(rng.randrange(10) for j in range(10)) for i in range(10000)]
    result={}
    for name in FEATURES:
        rows=[(x['n'],x['retained'],x[name],x[name+'_kept']) for x in blocks]
        for row in rows:contrast(*row)
        n,k,m,h=map(sum,zip(*rows))
        diffs=[]
        for sample in sampling:
            value=contrast(*map(sum,zip(*(rows[i] for i in sample))))
            if value is not None:diffs.append(value)
        diffs.sort()
        size=len(diffs)
        result[name]=dict(present=m,present_kept=h,absent=n-m,absent_kept=k-h,
            share_kept=h/k if k else None,difference_pp=contrast(n,k,m,h),
            undefined=10000-size,range_pp=[diffs[(size+39)//40-1],diffs[(39*size+39)//40-1]] if size else None)
    return dict(blocks=blocks,features=result)

def check(data=DATA):
    values=read(data/'selection.json')
    require(calculate(values['blocks'])==values,'recalculation')
    items=values['features']
    masked=read(data/'counts.json')['blocks']
    require(len(masked)==len(values['blocks'])==10,'author count')
    for x,y in zip(values['blocks'],masked.values()):
        require([x['n'],x['retained'],x['lower'],x['lower_kept']]==
            [y['cases'],y.get('accepted',0),y['low'],y.get('low_accepted',0)],'author block order')
    registered=read(data/'estimates.json')['sensitivity']
    require(registered['gap_undefined']==items['lower']['undefined'] and
        registered['retention_gap_pp']==items['lower']['range_pp'],'matched draws')
    d=read(data/'discovery.json')['frames']
    e=read(data/'extra.json')['blocks']
    s=read(data/'summary.json')['status']
    for row in items.values():
        require(row['present_kept']+row['absent_kept']==s['provisional'],'admissions')
    require(items['later']['present']==d['all']['with_late'] and
        items['later']['present_kept']==d['retained'].get('with_late',0),'later split')
    require(items['lower']['present']==e['survived']['lower']+e['did_not']['lower']
        and items['lower']['present_kept']==e['survived']['lower'],'lower split')
    print('verified five selection comparisons with 10,000 author resamples')

if __name__=='__main__':
    os.umask(0o077)
    if len(sys.argv)>1:
        lock(DATA/'selection.json',calculate(create(Path(sys.argv[2]))),sys.argv[1]=='seal')
    check()
