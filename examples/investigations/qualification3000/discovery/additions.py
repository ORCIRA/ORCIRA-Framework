from launch import *
from dossiers import authored
from later import additions
from matching import matches
from collections import defaultdict

def original(p):
    return [k+' ['+v['label']+'] '+v['text'] for k,v in p['sources'].items()] if p else ['No records supplied.']

def exhibit_views(root,cases,issue):
    a=alerts(root)
    close(root,'PQW',False)
    result={}
    for name,ids in roster(a,'W'):
        folder=root/name
        data=['\n'.join([opening(k,a[k]),*original(cases.get(k))]) for k in ids]
        send(folder,{'exhibits.txt':'\n\n'.join(data)+'\n',**{v:(STUDY/v).read_text() for v in ['SECOND.md','later.py']}},issue)
        lock(folder/'receipt.json',dict(plan=digest(folder/'plans.txt'),ids=ids,missing=[k for k in ids if k not in cases]),issue)
        if not issue:result.update(additions(folder))
    if not issue:require(result.keys()==a.keys(),'missing measurement group')
    return result

def order8(lane,k,n):
    return sorted(range(n),key=lambda i:commit(['08-mapping',lane,k,i]))

def assignment(root,issue):
    a=alerts(root)
    cases=authored(root)
    fixed,initial=freeze(root)
    later=exhibit_views(root,cases,False)
    lock(root/'new-plans.json',later,issue)
    reference={k:[q['text'] for q in cases[k]['claims']] if k in cases else v['issues'] for k,v in fixed.items()}
    for group in 'MN':
        for lane,ids in roster(a,group,3):
            d=root/lane
            rows=[];sizes={}
            for k in ids:
                issues=reference[k]
                index=order8(lane,k,len(issues))
                lines=[opening(k,a[k]),*original(cases.get(k))]
                for prefix,qs in [('P',initial[k]),('L',later[k]),('I',[issues[j] for j in index])]:
                    lines.extend([prefix+str(i)+' '+q for i,q in enumerate(qs,1)] or [prefix+' none'])
                rows.append('\n'.join(lines))
                sizes[k]=[len(initial[k]),len(later[k]),len(issues)]
            send(d,{'match-input.txt':'\n\n'.join(rows)+'\n',**{v:(STUDY/v).read_text() for v in ['MATCH.md','matching.py']}},issue)
            lock(d/'sizes.json',sizes,issue)
    return reference,later

def mapping8(root,issue):
    ref,later=assignment(root,False)
    frozen,w=freeze(root)
    m=defaultdict(list)
    for role in 'MN':
        for lane,ids in roster(ref,role,3):
            data=matches(root/lane)
            require(list(data)==ids,'mapper assignment')
            for k,v in data.items():
                inverse=sorted(range(len(ref[k])),key=order8(lane,k,len(ref[k])).__getitem__)
                for col in ['votes','later']:v[col]=[v[col][i] for i in inverse]
                m[k].append(v)
    require(set(m)==set(frozen) and all(len(v)==2 for v in m.values()),'missing votes')
    lock(root/'mappings.json',m,issue)
    return m,later
