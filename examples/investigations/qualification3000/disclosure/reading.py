"""Diagnostic for materially different interpretations of viewing, on initial reports only."""
from session import *
from collections import defaultdict,Counter
import re
def export(root):
    graph=f.GRAPHS['15']
    candidates={k:q for k,q in graph.q.items() if k in ('Q4','Q11','Q592','display','operator','actor-test','read','statement','asset-use','threshold','interaction','all-members','custody','controller','order') or re.search(r'\b(?:read|view|viewed|reading|human|person|personal|receipt)\b',q['prompt'],re.I)}
    menu='\n'.join(f"{k} | {q['prompt']} | {q['metadata'].get('usage','')}" for k,q in candidates.items())
    reports=load(root/'reports.json')
    items={};keys={}
    for n,groups in reports.items():
        for a in ['15','G15']:
            for i,r in groups[a][1][0].items():
                if r['q']!='GAP' and not re.search(r'\b(?:read|readers?|view(?:ed|ing)?|saw|seen|see|opened|opening|inspect(?:ed)?|accessed|examined|looked|reviewed)\b',r['claim'],re.I):continue
                token=pin(['view',n,a,i])[:8]
                keys[token]=[n,a,i,r['q']]
                items[token]=r['claim']
    assert len(items)==len(keys)
    save(root/'view-index.json',keys)
    save(root/'Meaning/catalog.txt',menu.encode())
    save(root/'Meaning/tests.txt',('\n'.join(k+' | '+items[k] for k in sorted(items))+'\n').encode())
    print('propositions',len(keys),'candidate questions',len(candidates))
if __name__=='__main__':export(Path(sys.argv[1]))

def views(root):
    keys=load(root/'view-index.json')
    choices=(root/'Meaning/view.txt').read_text().splitlines()
    rulings={};counts=Counter();stats=defaultdict(Counter);events=defaultdict(set)
    for line in choices:
        if not line.strip():continue
        code,result,test,note=map(str.strip,line.split('|'))
        assert code in keys and code not in rulings and result in ('fit','gap','unclear') and note
        rulings[code]=(result,test,note)
        n,a,i,q=keys[code]
        counts[result]+=1;stats[a][result]+=1;stats[a]['selected_'+q]+=1
        events[result].add(n);events[a+'_'+result].add(n);events['any'].add(n)
        if result=='gap' and q=='GAP':stats[a]['aligned_gap']+=1
    values=dict(screened=len(keys),reviewed=len(choices),decisions=counts,roles=stats,unique_cases={k:len(v)for k,v in events.items()},
        receipt=pin(rulings),menu=len((root/'Meaning/catalog.txt').read_text().splitlines()))
    save(HERE/'data/reading.json',values)
    print(values)
