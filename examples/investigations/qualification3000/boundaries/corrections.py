"""Citation exposure bounds from reference alternatives. No investigator outcome claims."""
from history9 import *

def exposure(values):
    result=Counter()
    for p in values:
        low=high=retained=0
        result['cases']+=1
        require(len(p['updates'])==2,'expected two corrections')
        for i,u in enumerate(p['updates']):
            result['updates']+=1
            for q in p['claims']:
                a,b=q['key'][i:i+2]
                require(a['sources'] and b['sources'],'insufficient key')
                hit=[u['withdraws'] in alternative for alternative in a['sources']]
                new=[u['id'] in alternative for alternative in b['sources']]
                same=a['answer']==b['answer']
                required=all(hit);possible=any(hit);renewed=all(new)
                group='stable_' if same else 'changed_'
                result['due']+=1
                result[group+'due']+=1
                low+=required;high+=possible;retained+=same and required
                for field,value in [('necessary',required),('possible',possible),('variable',possible and not required),
                        ('replacement',renewed),('both',required and renewed),('new_without_old',renewed and not possible)]:
                    result[group+field]+=int(value)
                    result[field]+=int(value)
        result['cases_variable']+=int(high>low)
        result['cases_stable_retired']+=int(retained>0)
    return dict(result)

def validate(data):
    for row in data.values():
        v=Counter(row)
        require(all(type(x)==int and x>=0 for x in v.values()),'negative count')
        require(v['updates']==2*v['cases'] and v['cases_variable']<=min(v['cases'],v['variable']),'case bound')
        require(v['cases_stable_retired']<=min(v['cases'],v['stable_necessary']),'stable count')
        for field in ('due','necessary','possible','variable','replacement','both','new_without_old'):
            require(v[field]==v['stable_'+field]+v['changed_'+field],'partition')
        for g in ('','changed_','stable_'):
            a,b,c,d,e,f,n=[v[g+k] for k in ('necessary','possible','variable','replacement','both','new_without_old','due')]
            require(a<=b<=n and c==b-a and e<=min(a,d) and f<=min(n-b,d) and e+f<=d<=n,'exposure')
    return data

def calculate(root,args):
    _,_,_,_,first,prior=history(*args)
    retained=read(root/'provisional.json')
    dropped=set(read(root/'reopen.json'))
    reserve=[v for k,v in prior.items() if k not in dropped]+list(retained.values())
    return validate(dict(proposed=exposure(read(root/'proposals.json').values()),incoming=exposure(retained.values()),
        reserve=exposure(reserve),first=exposure(first.values())))

def check():
    d=STUDY/'data'
    result=validate(read(d/'corrections.json'))
    ref=read(d/'carry.json')
    p=read(d/'summary.json')['proof']
    for name in ('first','incoming','reserve'):
        row=ref[name]
        c=Counter(result[name])
        require(c['cases']==row['n'] and c['due']==2*sum(row['issues'].values()),'scope')
    require(result['proposed']['due']==2*p['objectives'],'proposal population')
    require(result['incoming'].get('stable_both',0)==p.get('renewed',0),'retention')
    print('verified correction alternatives')

if __name__=='__main__':
    if len(sys.argv)>1:
        root,*args=map(Path,sys.argv[2:])
        lock(STUDY/'data/corrections.json',calculate(root,args),sys.argv[1]=='seal')
    check()
