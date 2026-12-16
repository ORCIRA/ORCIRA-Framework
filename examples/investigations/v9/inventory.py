"""Produce the per-question, per-outcome and per-transition audit. Never pool the three samples."""
from author import ANSWERS,HOME,NEW,MERGE,VERSION,baseline,build,short,triple,family,signature
from collections import Counter,defaultdict
from pathlib import Path
import json,csv,sys
sys.path.insert(0,str(HOME.parent))
from v7.structure import Graph
def read(f):return json.loads(f.read_bytes())
def rows(f):
    with f.open() as fd:return list(csv.DictReader(fd))
def save(f,table):
    with f.open('w') as fd:
        w=csv.DictWriter(fd,fieldnames=list(table[0]),lineterminator='\n')
        w.writeheader();w.writerows(table)
def keyed(lst):return {short(x['id']):x for x in lst}
def audit(out):
    prior=baseline()
    g=read(HOME/'shared/core.definition.json')
    assert g==build() and g['version']==VERSION
    old=Graph(HOME.parent/'v8r1/shared/core.definition.json')
    graph=Graph(HOME/'shared/core.definition.json')
    assert not g['dependencies'] and [l['id'] for l in g['metadata']['layers']]==['public']
    mapped={triple(e):short(e['id']) for e in g['transitions']}
    qp,ep=keyed(prior['questions']),keyed(prior['transitions'])
    qs,es=keyed(g['questions']),keyed(g['transitions'])
    assert 'plan' not in qs and not set(qs)&set(MERGE)
    assert len({json.dumps(signature(q),sort_keys=True) for q in qs.values()})==len(qs)
    stats=read(out/'checks/challenge.json')
    sweep=read(out/'complete/sweep.json')
    assert sweep['pin']==read(out/'replay/validation.json')['pin']
    assert sweep['pin']['sha256']==stats['sha256']==graph.pin['sha256']
    assert sweep['subsets']==stats['branches']['nonemptyPossible']
    assert sweep['returns']==stats['returns'] and sweep['maxima']==stats['forks']
    assert sweep['edges']==len(es) and sweep['questions']==len(qs)
    tested={r['edge']:r for r in rows(out/'checks/routes.csv')}
    assert set(tested)==set(es)
    freq=read(out/'compact/compact.json')['candidate']
    assert freq['sha256']==graph.pin['sha256']
    legacy={(r['kind'],r['id']):int(r['combined']) for r in rows(out/'legacy/legacy-coverage.csv')}
    trial=Counter()
    for f in sorted((HOME/'trial/retest').glob('R?.json')):
        steps=read(f)['steps']
        for v in steps:
            trial[v['q']]+=1
            if v['from']:
                parent=steps[v['from']-1]
                trial[mapped[parent['q'],parent['a'],v['q']]]+=1
    candidates={};links={};sides=defaultdict(list);incoming=Counter();changed=Counter()
    for k,e in es.items():
        s,a,t=triple(e)
        m=e['metadata'];scope=m['scopeRule']
        assert m['leadBasis'].strip() and m['activation']
        assert all(l in qs[s]['parameters'] and r in qs[t]['parameters'] for l,r in m.get('bindingMap',{}).items())
        record=tested[k]
        assert [int(record[f]) for f in ['target_answers','wrong_guards_rejected','unlinked_or_drifting_target_rejected']]==[3,2,1]
        status='added' if k not in ep else 'updated' if e!=ep[k] else 'retained'
        links[k]=dict(id=k,source=s,answer=a,target=t,change=status,scope=scope,reason=m['leadBasis'],
          carry=' '.join(m.get('retainBindings',[])),mapping=json.dumps(m.get('bindingMap',{}),sort_keys=True),
          resourcePath=m.get('resourcePath',''),requiredMatch=m.get('requiresIndependentMatch',''),
          onCycle=k in graph.cycles,returns=int(record['return_tests']),compact=freq['edgeCounts'][k],legacy=legacy['arrow',k],trial=trial[k])
        sides[s,a].append(t);incoming[t]+=1
        if status=='added':changed[a]+=1
    states=[]
    for k,q in qs.items():
        m=q['metadata'];criteria=q['assessmentCriteria']
        assert m['layerId']=='public' and q['parameters']['window']['required']
        assert set(criteria)==set(ANSWERS) and all(criteria[a].strip() for a in ANSWERS)
        assert q['prompt'].strip() and q['proposition'].strip() and q['evidenceRequirements'] and m['usage']
        mode='fresh' if k in graph.fresh else 'resume' if k in graph.entries else 'linked'
        candidates[k]=dict(id=k,domain=m['domain'],family=family(q),title=m['title'],prompt=q['prompt'],
            change='added' if k not in qp else 'updated' if q!=qp[k] else 'retained',
            entry=mode,proof=' '.join(m.get('resumePrerequisites',[])),params=' '.join(q['parameters']),
            incoming=incoming[k],**{a:len(sides[k,a]) for a in ANSWERS},onCycle=k in graph.cyclic,
            compact=freq['nodeCounts'][k],legacy=legacy['question',k],trial=trial[k],guidance=m['usage'])
        for a in ANSWERS:
            nexts=sides[k,a]
            states.append(dict(id=k,answer=a,criteria=criteria[a],eligible=len(nexts),targets=' '.join(nexts),
              ifStopped='Preserve gap and reopening evidence' if a=='unknown' else 'Retain scoped finding'))
    totals={}
    for name,items in [('questions',candidates),('edges',links)]:
        save(out/(name+'.csv'),list(items.values()))
        totals[name]=dict(total=len(items),unseen=sum(not (x['compact'] or x['legacy'] or x['trial']) for x in items.values()),
            changes=dict(Counter(x['change']for x in items.values())))
    # Rank missing examples by the closest known starting observation.
    # This is a test backlog, not a traversal default or incident frequency.
    def seen(x):
        return any(x[k] for k in ('compact','legacy','trial'))
    missing=[]
    for edge in links.values():
        if seen(edge):continue
        src=candidates[edge['source']]
        priority=('1' if edge['answer']!='yes' or edge['change']=='added' else '2') if seen(src) else ('3' if edge['onCycle'] else '4')
        missing.append(dict(priority=priority,sourceSeen=seen(src),sourcePrompt=src['prompt'],
            targetPrompt=candidates[edge['target']]['prompt'],**edge))
    save(out/'needs-examples.csv',sorted(missing,key=lambda x:(x['priority'],x['source'],x['answer'],x['target'])))
    save(out/'outcomes.csv',states)
    # The additional 16 are a focused reading of the archived evidence only.
    reviewed=read(HOME/'history-review.json')
    sourceCases={r['case']:r['sha256'] for r in rows(out/'legacy/legacy-cases.csv') if int(r['flaggedOutsideReplay'])}
    assert {k:v['source'] for k,v in reviewed.items()}==sourceCases
    flags=rows(out/'legacy/legacy-review.csv')
    detailed=[]
    for case,note in reviewed.items():
        flagged=[r for r in flags if r['case']==case]
        assert {r['visit'] for r in flagged}==set(note['observations'])
        decisions=[r for r in flagged if r['review']=='proposition or criteria changed']
        assert len(decisions)==int(bool(note['reassessedPredicate']))
        if decisions:assert decisions[0]['historicalAnswer']==note['reassessedPredicate']
        detailed.append(dict(case=case,predicate=decisions[0]['question'] if decisions else '',
            assessment=note['reassessedPredicate'],scope=note['scope'],basis=note['basis'],
            observations=' | '.join(k+' '+s for k,s in note['observations'].items()),source=note['source']))
    save(out/'historical-review.csv',detailed)
    retired=[]
    for kind,parent,current in [('question',qp,qs),('transition',ep,es)]:
        for k in sorted(parent.keys()-current.keys()):
            alias=g['metadata'][kind+'Aliases'].get(k,'')
            reason='Exact duplicate' if alias else 'Response proposal outside Core'
            if k.startswith('mail-rule-'):
                reason='Creating a rule identifies neither a process nor an attachment copy. Check the message and rule match first.'
            retired.append(dict(kind=kind,id=k,alias=alias,reason=reason))
    save(out/'retired.csv',retired)
    summary=dict(before=old.stats,after=graph.stats,addedByAnswer=dict(changed),coverage=totals,
        outcomes=len(states),noOutgoing=sum(not r['eligible']for r in states),controls=sum(stats['controls'].values()),
        isolatedResumes=[k for k,x in candidates.items() if x['entry']=='resume' and not x['incoming'] and not sum(x[a]for a in ANSWERS)])
    (out/'audit.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(totals,'New leads',changed,'Controls',summary['controls'])
    template=HOME/'explorer.html'
    if template.is_file():
        def counts(data):return {k:{f:v[f] for f in ['compact','legacy','trial','change']}for k,v in data.items()}
        payload=json.dumps(dict(graph=g,nodes=counts(candidates),edges=counts(links)),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
        assert template.read_text().count('__DATA__')==1
        (out/'ORCIRA-Core.html').write_text(template.read_text().replace('__DATA__',payload))
if __name__=='__main__':audit(Path(sys.argv[1]))
