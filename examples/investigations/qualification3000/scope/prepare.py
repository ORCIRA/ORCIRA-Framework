from scope_stage import *
from collections import defaultdict
def prepared(root):
    nominations=collect(root,'PQ')
    frozen,w=freeze(root)
    s=read(root/'scope-base.json')
    c=Counter(input=sum(len(a) for panel in nominations.values() for a in panel.values()),
              measurement=sum(map(len,w.values())))
    for k,v in s.items():
        seen=set()
        panels=[]
        for seq in v['votes']:
            selected=set()
            for x in seq:
                if x in ['o','z','p']:
                    c[{'o':'optional','z':'unsignaled','p':'procedural'}[x]]+=1
                else:
                    c['mapped']+=1
                    selected.update(map(int,x.split('+')))
            seen.update(selected)
            panels.append(selected)
        c['proposed']+=len(v['claims'])
        c['from_two']+=len(panels[0]&panels[1])
        c['from_one']+=len(panels[0]^panels[1])
        c['from_editor']+=len(v['claims'])-len(seen)
        c['additions']+=len(frozen[k]['review']['add'])
        c[frozen[k]['review']['status']]+=1
    return c

def origin_groups(base,final):
    sets=[]
    for series in base['votes']:
        sets.append({int(num) for x in series if x not in ('o','p','z') for num in x.split('+')})
    return ['challenger' if i>len(base['claims']) else ['editor','one','both'][sum(i in s for s in sets)]
            for i in range(1,len(final['issues'])+1)]

def alignment(base,final,two):
    size=len(final['issues'])
    require(len(two)==2 and all(len(v['votes'])==size for v in two),'semantic denominator')
    by=defaultdict(Counter)
    counts=Counter(cases=1,questions=size,added=len(final['review']['add']))
    for i,group in enumerate(origin_groups(base,final)):
        a,b=[v['votes'][i] for v in two]
        exact=int(a==b and a>0)
        counts['matched']+=exact
        counts['found_added']+=int(group=='challenger' and exact)
        counts['both_map']+=int(bool(a and b))
        counts['different_index']+=int(bool(a and b and a!=b))
        counts['liberal']+=int(bool(a or b))
        by[group].update(count=1,matched=exact,liberal=int(bool(a or b)))
    counts['complete']=int(counts['matched']==size)
    counts['case_sum']=counts['matched']/size
    counts['low']=int(2*counts['matched']<size)
    counts['upper']=1-counts['low']
    counts['flagged']=int(any(v['gap'] for v in two))
    counts['double_flag']=int(all(v['gap'] for v in two))
    counts['same_gap']=int(two[0]['gap']==two[1]['gap']!=0)
    return counts,by
