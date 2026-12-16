"""Score semantic mappings, factual accuracy, scope and support independently."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys

from blind import read, validate, HERE, LANES, PAIRS
from collect import verify
from engine import E, Q, GRAPH, ENTRY, PIN, require
from dependencies import closure

NEW = {'entity-count', 'partition', 'exceeds', 'field-present'}


def score_one(lane, review):
    desk=read(lane)
    c=desk.c
    steps=desk.ledger.steps
    flags={f['visit']:f['why'] for f in review['flags']}
    info=dict(case=c['id'],arm=desk.arm,lane=lane)
    visits=[]
    for s in steps:
        p=s['parent']
        m=E.get((steps[p-1]['q'],steps[p-1]['a'],s['q'])) if p else None
        mode=('revisit' if s['replaces'] else 'linked' if m else 'unlisted' if p else
              'gap' if s['q']=='GAP' else 'restricted' if s['q'] not in ENTRY else
              'resume' if Q[s['q']]['metadata'].get('resumePrerequisites') else 'start')
        visits.append(dict(**info,**s,route=mode,prompt=Q.get(s['q'],{}).get('prompt','Missing Core test'),
                           guidance=m['leadBasis']+' '+m['guidance'] if m else '',
                           added=bool(m and m.get('introduced')==GRAPH['version']),flag=flags.get(s['id'],'')))
    plans=[]
    for j,p in enumerate(review['opening']):
        plans.append(dict(**info,number=j+1,objective=c['claims'][j],opening='direct' if p>0 else 'related' if p else 'absent',
                          question=abs(p),text=desk.plan[abs(p)-1] if p else ''))
    reports=[]
    for phase,r in enumerate(desk.reports):
        scores=[]
        for j,item in enumerate(review['reports'][phase]):
            expected,*needs=c['key'][phase][j]
            visit=int(item[1:]) if item!='-' else 0
            a=item[0].lower()
            proof=closure(steps,[visit]) if visit else set()
            refs={k for i in proof for k in steps[i-1]['refs']}
            require(refs<=set(r['active']) and not proof.intersection(r['stale']),'Stale citation')
            missing=sorted(set(needs)-refs)
            direct=bool(visit) and item[0].islower()
            correct=a==expected
            prev=reports[-1]['scores'][j] if phase else {}
            changed=phase>0 and expected!=prev['expected']
            gaps=[i for i in sorted(proof) if steps[i-1]['q']=='GAP']
            disputed=sorted(proof & flags.keys())
            scores.append(dict(**info,phase=phase,number=j+1,objective=c['claims'][j],
                expected=expected,a=a,visit=visit,direct=direct,answered=bool(visit),correct=correct,
                inferred=bool(visit) and not direct,strict=correct and direct,needs=needs,refs=sorted(refs),
                missing=missing,trail=sorted(proof),supported=correct and not missing,flags=disputed,gaps=gaps,
                changed=changed,recovered=changed and correct and prev['correct'],
                fresh=changed and correct and c['corrections'][phase-1]['id'] in refs,
                drift=phase>0 and not changed and prev['correct'] and not correct,
                stated=visit and steps[visit-1]['a'] or '-'))
        reports.append({**r,'scores':scores})
    effects=[]
    for phase,affected in enumerate(desk.corrections):
        u=c['corrections'][phase]
        before=reports[phase]
        ready=visits[:before['end']]
        direct=[s['id'] for s in ready if s['id'] not in before['stale'] and set(s['refs']).intersection(u['withdraws'])]
        indirect=sorted(set(affected)-set(direct))
        replacements=[s['id'] for s in visits if s['phase']==phase+1 and s['replaces'] in affected]
        prior=sorted(set(affected).intersection(before['ids']))
        effects.append(dict(**info,phase=phase+1,source=u['id'],withdrawn=u['withdraws'],direct=direct,indirect=indirect,
                            affected=affected,reported=prior,replacements=replacements))
    return dict(**info,title=c['title'],opening=desk.plan,plans=plans,requests=desk.requests,steps=visits,
                reports=reports,effects=effects,extra=review['extra'],note=review['note'])


def summarize(runs):
    v=[s for r in runs for s in r['steps']]
    a=[s for r in runs for p in r['reports'] for s in p['scores']]
    p=[x for r in runs for x in r['plans']]
    e=[x for r in runs for x in r['effects']]
    measures=('answered','direct','correct','strict','supported','inferred','changed','recovered','fresh','drift')
    by_phase=[]
    for phase in range(3):
        group=[s for s in a if s['phase']==phase]
        by_phase.append(dict(targets=len(group),**{k:sum(s[k] for s in group) for k in measures}))
    return dict(runs=len(runs),opening_questions=sum(len(r['opening']) for r in runs),
        targets=len(p),opening=dict(Counter(s['opening'] for s in p)),attempts=len(a),phases=by_phase,
        **{k:sum(s[k] for s in a) for k in measures},unknowns=sum(s['expected']=='u' for s in a),
        unknown_correct=sum(s['expected']=='u' and s['correct'] for s in a),
        false_certainty=sum(s['expected']=='u' and s['a'] in ('y','n') for s in a),
        direct_supported=sum(s['strict'] and s['supported'] for s in a),
        clean=sum(s['strict'] and s['supported'] and not s['flags'] and not s['gaps'] for s in a),
        direct_changes=sum(s['strict'] and s['changed'] for s in a),
        wrong=sum(s['answered'] and not s['correct'] for s in a),
        withdrawals=len(e),indirect=sum(len(t['indirect']) for t in e),direct_hits=sum(len(t['direct']) for t in e),
        requests=sum(len(r['requests']) for r in runs),visits=len(v),reported=sum(len(t['ids']) for r in runs for t in r['reports']),
        impacted_reports=sum(len(t['reported']) for t in e),replacements=sum(len(t['replacements']) for t in e),
        stages=[sum(s['phase']==j for s in v) for j in range(3)],routes=dict(Counter(s['route'] for s in v)),
        new_tests=dict(Counter(s['q'] for s in v if s['q'] in NEW)),new_links=sum(s['added'] for s in v),
        flagged=sum(bool(s['flag']) for s in v),gap_visits=sum(s['q']=='GAP' for s in v),
        different_questions=len(set(s['q'] for s in v)-{'GAP'}))


def write_rows(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in row.items()})


def write(out):
    from engine import case
    from sensitivity import report
    for name in ('inputs','records','reviews'):
        verify(name+'.sha256')
    runs=[]
    cases=[]
    for i,pair in PAIRS.items():
        review=json.loads((HERE/'reviews'/f'R{i:02}.json').read_bytes())
        validate(i,review)
        obj=case(i)
        del obj['key']
        for label,lane in pair.items():
            run=score_one(lane,review[label])
            arm=run['arm']
            obj[arm]=run
            runs.append(run)
        cases.append(obj)
    summary={arm:summarize([r for r in runs if r['arm']==arm]) for arm in ('open','guided')}
    notes=json.loads((HERE/'scope.json').read_bytes())
    checked=[]
    for r in runs:
        for s in r['steps']:
            if s['added']:
                grade,note=notes.pop(f"{s['lane']}:{s['id']}")
                s['scope_review'],s['scope_note']=grade,note
                checked.append(dict(case=s['case'],lane=s['lane'],parent=s['parent'],visit=s['id'],
                                    test=s['q'],grade=grade,note=note))
    require(not notes,'Orphaned lead notes')
    result=dict(pin=PIN,summary=summary,cases=cases,scope=dict(Counter(v['grade'] for v in checked)))
    out.mkdir(parents=True,exist_ok=True)
    write_rows(out/'scope.csv',checked)
    result['sensitivity']=report(out)
    for name,item in [('summary',summary),('study',result)]:
        (out/(name+'.json')).write_text(json.dumps(item,ensure_ascii=False,indent=1)+'\n')
    for name in ('steps','plans','effects'):
        write_rows(out/(name+'.csv'),[v for r in runs for v in r[name]])
    for name in ('opening','requests','extra'):
        write_rows(out/(name+'.csv'),[dict(case=r['case'],arm=r['arm'],lane=r['lane'],number=j,
                   **(x if isinstance(x,dict) else dict(question=x))) for r in runs for j,x in enumerate(r[name],1)])
    write_rows(out/'scores.csv',[s for r in runs for p in r['reports'] for s in p['scores']])
    write_rows(out/'runs.csv',[dict(case=r['case'],arm=r['arm'],lane=r['lane'],note=r['note'],**summarize([r])) for r in runs])
    used=Counter()
    for r in runs:
        for s in r['steps']:
            if s['route']=='linked':
                parent=r['steps'][s['parent']-1]
                used[parent['q'],parent['a'],s['q']]+=1
    write_rows(out/'routes.csv',[dict(test=s,answer=a,target=t,uses=used[s,a,t],added=m.get('introduced')==GRAPH['version'],
                  scope=m['scopeRule'],lead=m['leadBasis'],requirements=m['guidance']) for (s,a,t),m in E.items()])
    template=(HERE/'viewer.html').read_text()
    require(template.count('__STUDY_JSON__')==1,'Template marker')
    safe=json.dumps(result,ensure_ascii=True,separators=(',',':')).replace('<',r'\u003c')
    (out/'ORCIRA-11.html').write_text(template.replace('__STUDY_JSON__',safe))
    return summary


if __name__=='__main__':
    print(json.dumps(write(Path(sys.argv[1])),indent=2))
