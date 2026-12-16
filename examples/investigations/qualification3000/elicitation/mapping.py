"""Masked semantic matching. No reference timing, evidence or verdicts supplied."""
from wave import *
from match import ratings

def labels(lane,k):
    return sorted('PQ',key=lambda panel:commit([lane,k,panel]))

def project(a,panels,cases,lane,ids):
    prompt=[]
    counts={}
    for k in ids:
        section=[opening(k,a[k])]
        nums=[len(cases[k]['claims'])]
        for label,panel in zip('AB',labels(lane,k)):
            prompts=panels[panel][k]
            nums.append(len(prompts))
            section.extend(f'{label}{j} {text}' for j,text in enumerate(prompts,1))
        section.extend('Issue '+str(j)+' '+q['text'] for j,q in enumerate(cases[k]['claims'],1))
        counts[k]=nums
        prompt.append('\n'.join(section))
    return '\n\n'.join(prompt)+'\n',counts

def projected(root,cases,issue):
    panels=read(root/'plan-lock.json')
    a=read(root/'alert-lock.json')
    for panel in 'MN':
        for role,ids in roster(cases,panel,n=2):
            text,sizes=project(a,panels,cases,role,ids)
            send(root/role,{'mapping.txt':text,'MAP.md':(BASE/'MAP.md').read_text(),
                'match.py':(BASE/'match.py').read_text()},issue)
            lock(root/role/'sizes.json',sizes,issue)

def maps(root,cases,issue=False):
    projected(root,cases,False)
    result={k:[] for k in cases}
    for panel in 'MN':
        for role,ids in roster(cases,panel,n=2):
            votes=ratings(root/role)
            for k in ids:
                v=votes[k]
                p,q=labels(role,k)
                result[k].append({p:v['A'],q:v['B'],'gap':v['gap'],'reason':v['reason']})
    require(all(len(v)==2 for v in result.values()),'maps incomplete')
    lock(root/'maps.json',result,issue)
    return result
