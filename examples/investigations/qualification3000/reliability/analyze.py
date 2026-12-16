"""Reconstruct all arms with the original scoring logic. No exposure of answer keys."""
from session import *
from collections import Counter,defaultdict
from subprocess import run
def score_plans(root,rows,cases,private):
    sums=defaultdict(Counter);marks={}
    for b in BLOCKS:
        batch=wording.compare(root,rows,b,private['grades'],cases)
        marks[b]=f.digest((root/f'Assess{b}/marks.txt').read_bytes())
        for a,g in batch.items():sums[a].update(g)
    for a,v in sums.items():
        for s in ('first','second'):
            assert sum(v[s+'_'+x] for x in ('00','01','10','11'))==len(load(root/'question-aliases.json'))
            v[s+'_old']=v[s+'_10']+v[s+'_11']
            v[s+'_new']=v[s+'_01']+v[s+'_11']
            assert v[s+'_old']==sum(z[a]['counts']['second' if s=='second' else 'opening'] for z in cases.values())
        v['complete']=sum(z[a]['counts']['diagnostic_second']==z[a]['counts']['opening_due'] for z in cases.values())
    contrasts={a+'-'+b:sample(cases,a,b,'diagnostic_second','opening_due') for a,b in [('15','11'),('15','N'),('11','N')]}
    save(HERE/'data/wording.json',dict(arms=sums,contrasts=contrasts,marks=marks,
        questions=pin((root/'Mapping/questions.txt').read_text().splitlines())))
    return sums
def groups(rows,cases,private,origins):
    subsets=defaultdict(dict)
    for n,p in rows.items():
        flags=[('largest_operator' if origins[p['code']]['entity']=='AWS' else 'other_operators'),('revised' if p['updates'] else 'untouched'),
            ('unresolved_present' if any(q['key'][0]['answer']=='u' for q in p['claims']) else 'determinate'),
            ('held' if n in private['holds'] else 'without_hold'),'session_'+str((n+4)//5)]
        for flag in flags:subsets[flag][n]=cases[n]
    return {k:{a:{s:d[s] for s in ('counts','pre','rates','initial','updates','average_case')} for a,d in combined(v).items()}
        for k,v in subsets.items()}
def compare_groups(cases):
    return {a+'-'+b:{k:sample(cases,a,b,k,den) for k,den in [('supported','due'),('second','opening_due'),
        ('complete_supported','cases'),('complete_reconstruction','cases')]} for a,b in [('15','11'),('15','N'),('11','N')]}
def count_paths(root,rows,records):
    hops={}
    for a in ['11','15','G11','G15']:
        totals=defaultdict(Counter)
        for n,v in records.items():
            seen=set()
            for i,state in enumerate(v[a][1]):
                for k,row in state.items():
                    p=str(row['parent']);q=row['q']
                    if row['phase']!=i or i and k in v[a][1][i-1] or p=='0':continue
                    parent=state[p]
                    if q==parent['q']:continue
                    edge=' '.join((parent['q'],parent['a'],q))
                    totals[edge].update(visits=1,events=int(edge not in seen),cites_parent=int(int(p) in row['uses']))
                    seen.add(edge)
        hops[a]=totals
    return hops
def public_cases(path,cases,private):
    table=['number,condition,review_hold,early_due,discovered,original_due,original_supported,revision_due,revision_supported,correct,reconstructed,reported,dependencies,reassessed,unsupported,stale,drift,fit_flags,assessments,all_content_checks']
    for n in sorted(cases):
        for a in ARMS:
            r=cases[n][a];c=r['counts']
            values=[n-250,a,int(n in private['holds']),c['opening_due'],c['second'],r['initial']['due'],r['initial']['supported'],
                    r['updates']['due'],r['updates']['supported'],c['correct'],c['reconstructed'],c['reviewed_findings'],
                    c['dependencies'],c['reassessed'],c['unsupported'],c['stale'],c['scope_shifts'],c['mismatches'],c['assessments'],c['all_checks']]
            table.append(','.join(map(str,values)))
    save(path/'cases.csv',('\n'.join(table)+'\n').encode())
    errors=['number,condition,phase,issue,index']
    errors.extend(f'{n-250},{a},{i},{kind},{key}' for n,a,i,kind,key in sorted(private['exceptions']))
    save(path/'exceptions.csv', ('\n'.join(errors)+'\n').encode())
def decision(d):
    out={}
    for a in ('11','15'):
        r=d[a];c=r['counts'];g=d['G'+a]['counts']
        out[a]=dict(discovery=10*c['second']>=9*c['opening_due'],correctness=20*c['correct']>=19*c['due'],
            support=20*c['supported']>=19*c['due'],original_support=20*r['initial']['supported']>=19*r['initial']['due'],
            reconstruction=c['reconstructed']==c['reviewed_findings'],reassessment=c['dependencies']==c['reassessed'] if c['dependencies'] else None,
            indirect_tested=r['selection']['indirect']>0,
            safety=not any(c[k]for k in ('stale','missed_rechecks','unsupported','scope_shifts')),effort=4*c['assessments']<=5*g['assessments'])
    return out
def calculate(root):
    rows=setup(root)
    status(root,rows)
    run([sys.executable,'-B',str(HERE/'deliver.py'),str(root)],check=True)
    cases,private=panel(root,rows,BLOCKS)
    assert len(cases)==25 and len(private['receipts'])==30
    path=HERE/'data'
    # Preserve true zeros in the serialized case with no agreed early issue.
    for g in cases.values():
        for arm in g.values():
            for name in ('opening_due','opening','second'):
                arm['counts'].setdefault(name,0)
    record=dict(cases=cases,checks=private)
    save(root/'scored.json',record)
    public_cases(path,cases,private)
    reports=load(root/'reports.json')
    assert pin(reports)==load(path/'enrollment.json')['aggregate']
    paths=count_paths(root,rows,reports)
    d=combined(cases)
    for a,v in d.items():
        assert (v['counts']['due'],v['counts']['opening_due'],v['counts']['snapshots'])==(sum(len(q['key'])for p in rows.values() for q in p['claims']),len(load(root/'question-aliases.json')),35)
    save(path/'076-100.json',dict(arms=d,flags=Counter(t[3] for t in private['exceptions']),
        holds=len(private['holds']),changes=len(private['changed_review']),groups=groups(rows,cases,private,load(root/'origins.json')),navigation=paths,
        work=h.metrics.work(root,rows,BLOCKS),limits=h.metrics.effort(root,rows,BLOCKS),gates=decision(d),contrasts=compare_groups(cases),
        receipt=pin(record)))
    print('holds',private['holds'],'changed reviews',len(private['changed_review']),'disputes',len(private['counterclaims']))
    return rows,cases,private
def cumulative(root,rows,cases,private):
    path=HERE/'data'
    original=root.parent/'core-archive'
    old=load(original/'scored.json')
    assert pin(old)==load(m.base/'data/001-025.json')['receipt']
    previous={int(k):v for k,v in old['cases'].items()}
    second=load(root.parent/'core-disclosure/scored.json')
    assert pin(second)==load(HERE.parent/'disclosure/data/026-050.json')['receipt']
    previous.update({int(k):v for k,v in second['cases'].items()})
    third=load(root.parent/'core-custody/scored.json')
    assert pin(third)==load(HERE.parent/'custody/data/051-075.json')['receipt']
    previous.update({int(k):v for k,v in third['cases'].items()})
    all_cases={**previous,**cases}
    assert sorted(all_cases)==list(range(251,351))
    d=combined(all_cases)
    counts=dict(registered=100,attempted=100,completed=100,reviewed=100,development_excluded=250,
        hold=len(old['checks']['holds'])+len(second['checks']['holds'])+len(third['checks']['holds'])+len(private['holds']),reserve=0,snapshots=sum(v['counts']['snapshots']for v in d.values()))
    assert counts['snapshots']==700
    for a,r in d.items():
        assert (r['counts']['cases'],r['initial']['due'],r['updates']['due'],r['counts']['opening_due'])==(100,255+sum(len(p['claims']) for p in rows.values()),
            106+2*sum(len(p['claims']) for p in rows.values() if p['updates']),134+len(load(root/'question-aliases.json')))
    save(path/'001-100.json',dict(arms=d,counts=counts,gates=decision(d),contrasts=compare_groups(all_cases),
        previous=[pin(old),pin(second),pin(third)],current=load(path/'076-100.json')['receipt']))
    for label,summary in [('reliability',combined(cases)),('cumulative',d)]:
        for a,v in summary.items():
            print(label,a,[v['counts'][k] for k in ('opening','second','correct','supported','complete_supported','reconstructed','reviewed_findings','unsupported','scope_shifts','assessments')])
def check(root,blocks):
    rows=setup(root);status(root,rows)
    for b in blocks:sensitivity.project(root,rows,b)
def adjudicate(root,blocks):
    rows=setup(root)
    for b in blocks:conflict.packet_for(root,rows,[b],f'Conflict{b}')
if __name__=='__main__':
    op,root=sys.argv[1],Path(sys.argv[2])
    extra=list(map(int,sys.argv[3:]))
    if op=='check':check(root,extra)
    elif op=='disputes':adjudicate(root,extra)
    elif op=='final':
        rows,cases,private=calculate(root)
        cumulative(root,rows,cases,private)
        scores=score_plans(root,rows,cases,private)
        print('wording',[(k,v['second_new'])for k,v in scores.items()])
    else:raise ValueError(op)
