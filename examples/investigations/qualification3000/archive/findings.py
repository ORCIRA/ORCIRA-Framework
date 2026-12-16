"""Preserve the original scores and report materially disputed readings separately."""
from run import *
from collections import defaultdict,Counter
def audit(root):
    cases=load(root/'scored.json')
    keys=load(root/'packets.json')
    reports=load(root/'reports.json')
    assert pin(reports)==load(HERE/'data/enrollment.json')['aggregate']
    assert pin(cases)==load(HERE/'data/001-025.json')['receipt']
    flags=cases['checks']
    decisions={};choices={}
    for record in sorted(root.glob('Conflicts*.json')):
        ids=load(record)
        lines=(record.with_suffix('')/'rulings.txt').read_text().splitlines()
        for line in lines:
            token,letters,cites,basis=line.split('|')
            n,i,j,verdicts=ids[token]
            assert token not in decisions and basis.strip() and set(cites)<=set(f.active(keys[n-251],i))
            assert sorted(letters)==verdicts
            choices[n,i,j]=letters;decisions[token]=[n,i,j,letters,cites,basis]
    assert set(choices)=={tuple(k)for k,v in flags['counterclaims']}
    assert {k[0]for k in choices}==set(flags['holds']) and not flags['changed_review']
    summaries={}
    scores=[]
    for a in ARMS:
        counts=Counter();uncertain=Counter()
        for n,group in flags['grades'].items():
            for t,marks in enumerate(group[a]):
                for j,value in enumerate(marks[2]):
                    if keys[int(n)-251]['claims'][j]['key'][t]['answer']=='u':
                        uncertain['due']+=1;uncertain['supported']+=value=='U'
                    alts=choices.get((int(n),t,j))
                    if alts and value.isupper() and value.lower() in alts and value!='U':counts['extra_under_other_scope']+=1
        totals=load(HERE/'data/001-025.json')['arms'][a]['counts']
        summaries[a]=dict(uncertain=uncertain,locked=totals['supported'],
            alternate=totals['supported']+counts['extra_under_other_scope'])
    hops={}
    for a in ['15','G15']:
        totals=defaultdict(Counter)
        for n,v in reports.items():
            seen=set()
            for i,state in enumerate(v[a][1]):
                for k,row in state.items():
                    p=str(row['parent']);q=row['q']
                    if row['phase']!=i or i and k in v[a][1][i-1] or p=='0':continue
                    if state[p]['q']!='statement' or state[p]['a']!='y' or q=='statement':continue
                    totals[q].update(visits=1,events=int(q not in seen),cites_parent=int(int(p) in row['uses']))
                    seen.add(q)
        hops[a]=totals
    for ns,v in cases['cases'].items():
        n=int(ns)
        c=v['15']['counts']
        scores.append([n-250,int(n in flags['holds']),c['opening_due'],c['second'],c['due'],c['supported'],c['reconstructed'],c['reviewed_findings'],
            c['assessments'],v['G15']['counts']['assessments'],c['mismatches'],c['all_checks']])
    text=['event,held,early_due,discovered,all_due,supported,reconstructed,reported,assessments,guided_assessments,test_fit_flags,content_checks']
    text+= [','.join(map(str,r)) for r in sorted(scores)]
    save(HERE/'data/cases.csv',('\n'.join(text)+'\n').encode())
    save(HERE/'data/interpretation.json',dict(conflicts=len(choices),scope=pin(decisions),answers=summaries,statement_followups=hops))
    print('material conflicts',len(choices),'undisputed cases',len(scores)-len(flags['holds']))
if __name__=='__main__':audit(Path(sys.argv[1]))
