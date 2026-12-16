"""Offline draft.11 qualification evidence. Preserve cases as statistical units."""
import csv
import hashlib
import json
import math
import random
import statistics
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict, deque
from pathlib import Path

HOME = Path(__file__).resolve().parent
BASE = HOME.parent / 'v11'
DATA = HOME / 'data'
PIN = '8bfef45a2e0e7ac218dc01e9377925aa5d46a197c8f1d9b94690c9ebe0146003'
ARMS = ('open', 'guided')
CLASSES = ('y','n','u')


def check(ok, why):
    if not ok:
        raise ValueError(why)


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def tab(path, data):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(data)


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')


def fraction(a, b):
    return a/b if b else None


def kappa(pairs):
    a,b = (Counter(v[i] for v in pairs) for i in (0,1))
    n = len(pairs)
    observed = fraction(sum(x==y for x,y in pairs),n)
    expected = fraction(sum(a[x]*b[x] for x in a),n*n)
    return dict(total=n, raw=observed, kappa=(observed-expected)/(1-expected) if n and expected<1 else None)


def nearest(values, p):
    return sorted(values)[max(0,math.ceil(len(values)*p)-1)]


def zero_limit(n, alpha=.05):
    check(n>0 and 0<alpha<1, 'Invalid zero-event design')
    return -math.expm1(math.log(alpha)/n)


def minimum_trials(ceiling, alpha=.05):
    check(0<ceiling<1 and 0<alpha<1,'Invalid risk level')
    return math.ceil(math.log(alpha) / math.log1p(-ceiling))


def structural(graph, study, out):
    short=lambda v:v.rsplit(':',1)[-1]
    nodes={short(q['id']):q for q in graph['questions']}
    check(len(nodes)==len(graph['questions']), 'Question ID collision')
    entry={short(k) for k in graph['entryQuestionIds']}
    roots={k for k in entry if not nodes[k]['metadata'].get('resumePrerequisites')}
    fan=defaultdict(set)
    links={}
    for e in graph['transitions']:
        s,t=short(e['sourceQuestionId']),short(e['targetQuestionId'])
        a=e['guardOutcome']
        key=(s,a[0],t)
        check(s in nodes and t in nodes and a in ('yes','no','unknown') and key not in links, 'Transition')
        m=e['metadata']
        check(m['guidance'] and m['leadBasis'], 'Missing link requirements')
        for k in m.get('retainBindings',()):
            check(all(k in nodes[x]['parameters'] for x in (s,t)), 'Invalid binding')
        fan[s,a[0]].add(t)
        links[key]=m
    edges={s:set().union(*(fan[s,a] for a in CLASSES)) for s in nodes}
    def distances(starts):
        d={k:0 for k in sorted(starts)}
        queue=deque(d)
        while queue:
            x=queue.popleft()
            for y in sorted(edges[x]):
                if y not in d:
                    d[y]=d[x]+1
                    queue.append(y)
        return d
    reachable={k:set(distances([k])) for k in nodes}
    fresh=distances(roots)
    all_entries=distances(entry)
    size={v:sum(v in reachable[t] for t in reachable[v]) for v in nodes}
    components={min(t for t in reachable[v] if v in reachable[t]) for v in nodes}
    node_uses=Counter()
    link_uses=Counter()
    answer_uses=Counter()
    for c in study['cases']:
        for arm in ARMS:
            steps=c[arm]['steps']
            for v in steps:
                if v['q'] in nodes:
                    node_uses[v['q']]+=1
                    answer_uses[v['q'],v['a']]+=1
                if v['parent']:
                    prev=steps[v['parent']-1]
                    key=(prev['q'],prev['a'],v['q'])
                    if key in links:
                        link_uses[key]+=1
    detail=[dict(question=q,entry='fresh' if q in roots else 'resume' if q in entry else 'linked',
                 structural_distance=fresh.get(q,''),strong_component_size=size[q],
                 yes=len(fan[q,'y']),no=len(fan[q,'n']),unknown=len(fan[q,'u']),
                 visits=node_uses[q],outcomes_observed=sum(answer_uses[q,a]>0 for a in CLASSES),
                 prompt=nodes[q]['prompt']) for q in nodes]
    tab(out/'questions.csv',detail)
    tab(out/'connections.csv',[dict(source=s,guard=a,target=t,visits=link_uses[s,a,t],
        cyclic=s in reachable[t],new=m.get('introduced')==graph['version'],guidance=m['guidance'])
        for (s,a,t),m in links.items()])
    return dict(questions=len(nodes),links=len(links),fresh=len(roots),resume=len(entry-roots),
        reachable_from_fresh=len(fresh),reachable_including_resume=len(all_entries),
        max_minimum_hops=max(fresh.values()),components=len(components),
        largest_component=max(size.values()),edges_in_cycles=sum(s in reachable[t] for s,a,t in links),
        guard_fanout={a:dict(Counter(len(fan[q,a]) for q in nodes)) for a in CLASSES},
        guarded_outcomes=len(nodes)*3,observed_outcomes=len(answer_uses),
        observed_questions=len(node_uses),observed_links=len(link_uses),observed_link_uses=sum(link_uses.values()),
        previewed_new_links=sum(m.get('introduced')==graph['version'] for m in links.values()),
        observed_new_links=sum(links[k].get('introduced')==graph['version'] for k in link_uses))


def one_case(r):
    plans=r['plans']
    reports=r['reports']
    scores=[s for p in reports for s in p['scores']]
    check(len(scores)==len(plans)*3,'Incomplete trial')
    direct=sum(s['direct'] and s['a']==s['expected'] for s in scores)
    strong=sum(s['direct'] and s['a']==s['expected'] and not s['missing'] for s in scores)
    clean=sum(s['direct'] and s['a']==s['expected'] and not s['missing'] and not s['flags'] and not s['gaps'] for s in scores)
    strict_changes=changes=0
    for a,b in zip(reports,reports[1:]):
        for x,y in zip(a['scores'],b['scores']):
            if x['expected']!=y['expected']:
                changes+=1
                strict_changes+=all(z['direct'] and z['correct'] for z in (x,y))
    stale=sum(bool(set(p['ids']) & set(p['stale'])) for p in reports)
    unknown=[s for s in scores if s['expected']=='u']
    return dict(case=r['case'],arm=r['arm'],targets=len(plans),pursued=sum(x['opening']=='direct' for x in plans),
        scored=len(scores),direct=direct,direct_cited=strong,clean=clean,
        inferred=sum(s['inferred'] and s['correct'] for s in scores),recovered=sum(s['correct'] for s in scores),
        unknown=len(unknown),false_certainty=sum(s['a'] in ('y','n') for s in unknown),
        explicit_unknown=sum(s['direct'] and s['a']=='u' for s in unknown),
        changes=changes,changes_explicit_both=strict_changes,reports=len(reports),stale_reports=stale,
        direct_withdrawal=sum(len(e['direct']) for e in r['effects']),indirect_withdrawal=sum(len(e['indirect']) for e in r['effects']),
        reconfirmations=sum(len(e['replacements']) for e in r['effects']),
        submitted_ids=sum(len(p['ids']) for p in reports),requests=len(r['requests']),visits=len(r['steps']),initial_visits=reports[0]['end'],
        reports_all_targets_cited=sum(all(s['direct'] and s['correct'] and not s['missing'] for s in p['scores']) for p in reports))


def grouped(sample):
    by_arm={arm:Counter() for arm in ARMS}
    for pair in sample:
        for arm in ARMS:
            by_arm[arm].update({k:v for k,v in pair[arm].items() if isinstance(v,int)})
    x,y=by_arm['open'],by_arm['guided']
    return dict(direct=x['direct']/x['scored'],cited=x['direct_cited']/x['scored'],
        cited_difference=x['direct_cited']/x['scored']-y['direct_cited']/y['scored'],
        direct_changes=fraction(x['changes_explicit_both'],x['changes']),
        efficiency=x['visits']/y['visits'])


def resample(pairs, n=10000):
    # Resample complete scenarios, keeping the two arms and the three reports together.
    rng=random.Random(110619)
    base=grouped(pairs)
    simulations=[grouped(rng.choices(pairs,k=len(pairs))) for _ in range(n)]
    omitted=[grouped(pairs[:i]+pairs[i+1:]) for i in range(len(pairs))]
    return {name:dict(estimate=v,p025=nearest([x[name] for x in simulations if x[name] is not None],.025),
                      p975=nearest([x[name] for x in simulations if x[name] is not None],.975),
                      omit_one_min=min(x[name] for x in omitted if x[name] is not None),
                      omit_one_max=max(x[name] for x in omitted if x[name] is not None))
            for name,v in base.items()}


def class_results(reports):
    # Never assign inferred or absent answers to Unknown.
    values=[(s['expected'],s['a'] if s['direct'] else '-') for r in reports for p in r['reports'] for s in p['scores']]
    confusion=Counter(values)
    result=[]
    for a in CLASSES:
        n=sum(t==a for t,p in values)
        predicted=sum(p==a for t,p in values)
        tp=confusion[a,a]
        result.append(dict(verdict=a,targets=n,direct_answers=predicted,correct=tp,
                    recall=fraction(tp,n),precision=fraction(tp,predicted),f1=fraction(2*tp,n+predicted),
                    no_explicit=confusion[a,'-']))
    return result


def check_alerts(guide, alerts):
    # Independent of the summary columns, based on the same upstream export.
    groups=defaultdict(dict)
    for a in alerts:
        i,j=int(a['ordinal']),int(a['item'])
        count,impact=int(a['rows']),int(a['impact_marker'])
        check(j not in groups[i] and count>0 and impact in (0,1),'Invalid alert group')
        groups[i][j]=(count,impact)
    check(set(groups)==set(range(1,len(guide)+1)), 'Alert coverage mismatch')
    derived={}
    for i,g in enumerate(guide,1):
        items=groups[i]
        check(set(items)==set(range(1,len(items)+1)), 'Missing alert item')
        n=sum(x[0] for x in items.values())
        m=sum(x[1] for x in items.values())
        check((i,n,len(items),m)==tuple(int(g[k]) for k in ('ordinal','rows','alerts','explicitImpactAlerts')),
              'Summary vs alert projection mismatch at '+str(i))
        derived[str(i)]=len(items)
    return derived


def documentary(out):
    for line in (HOME/'data.sha256').read_text().splitlines():
        digest,name=line.split()
        check(hashlib.sha256((HOME/name).read_bytes()).hexdigest()==digest,'Input drift '+name)
    tables={k:rows(DATA/(v+'.csv')) for k,v in [('guide','guide'),('nist','units'),('vcdb','vcdb')]}
    g,v=tables['guide'],tables['vcdb']
    tables['counts']=check_alerts(g,rows(DATA/'alerts.csv'))
    with tempfile.TemporaryDirectory() as tmp:
        dump(Path(tmp)/'facts.json',tables)
        subprocess.run(['node',HOME/'documentary.mjs',BASE,tmp,out/'documentary.json'],check=True)
    series=json.loads((out/'documentary.json').read_text())
    sig=rows(DATA/'guide-signatures.csv')
    wa=json.loads((DATA/'washington.json').read_text())
    reg=json.loads((DATA/'regulators.json').read_text())
    umd=json.loads((DATA/'umd.json').read_text())
    splits=rows(DATA/'excytin.csv')
    train,test=([r for r in splits if r['split']==key] for key in ('train','test'))
    ids=lambda part:{r['incident'] for r in part}
    return dict(excytin_legacy=dict(training=sum(int(r['items']) for r in train),
                test=sum(int(r['items']) for r in test),test_nonblank=sum(int(r['nonblank']) for r in test),
                train_incidents=len(ids(train)),test_incidents=len(ids(test)),
                overlapping_incidents=len(ids(train)&ids(test)),
                matching_test_text=sum(int(r['test_items_also_in_train']) for r in test)),
        guide=dict(groups=sum(int(a['incidents']) for a in sig),
           mapped=sum(int(a['incidents']) for a in sig if a['topics']),signatures=len(sig),nested_groups=len(g),
           broad=sum(bool(a['topics']) for a in g),narrow=sum(bool(a['narrowTopics']) for a in g),
           evidence_rows=sum(int(a['rows']) for a in g),alert_groups=sum(tables['counts'].values()),
           impact_markers=sum(int(a['explicitImpactAlerts']) for a in g),
           fully_marked=sum(a['explicitImpactAlerts']==a['alerts'] for a in g)),
        vcdb=dict(rows=len(v),distinct_source_hashes=len({a['source_sha256'] for a in v}),
           patterns=len({a['pattern'] for a in v}),timing_complete=sum(a['timing_complete']=='True' for a in v)),
        nist=dict(pairs=len(tables['nist']),files=len({a['file'] for a in tables['nist']})),
        washington={k:sum(int(r[k]) for r in wa) for k in wa[0] if k!='databreachcause'},
        washington_cyber=next(a for a in wa if a['databreachcause']=='Cyberattack'),
        ico_reports=reg['ico']['reports'],ico_cyber=reg['ico']['cyberReports'],
        cnil_notifications=reg['cnil']['notificationsAllCauses'],umd_events=umd['event_rows'],
        table_controls=series)


def evaluate(replay,out):
    graph=BASE/'shared/core.definition.json'
    study=json.loads((replay/'study.json').read_text())
    check(hashlib.sha256(graph.read_bytes()).hexdigest()==study['pin']==PIN, 'Wrong graph')
    check(hashlib.sha256((replay/'study.json').read_bytes()).hexdigest()==
        '7a951dd6b03953c2bd482da3a48c6e81430042a6af585fcc5124b7f8aff638f9','Replayed study changed')
    cases=study['cases']
    pairs=[{a:one_case(c[a]) for a in ARMS} for c in cases]
    check(len(pairs)==len(set(p['open']['case'] for p in pairs))==12,'Bad case count')
    check(all(p['open']['case']==p['guided']['case'] for p in pairs),'Unpaired arm')
    tab(out/'paired.csv',[p[a] for p in pairs for a in ARMS])
    arms={}
    for a in ARMS:
        sample=[p[a] for p in pairs]
        total={k:sum(c[k] for c in sample) for k,v in sample[0].items() if isinstance(v,int)}
        total['context_attached']=sum(any(v['refs'] for v in c[a]['steps']) for c in cases)
        total['cases_all_targets_cited']=sum(c['scored']==c['direct_cited'] for c in sample)
        visits=[c['visits'] for c in sample]
        total.update(median_visits=statistics.median(visits),p90_visits=nearest(visits,.9),
                     visits_per_cited_answer=total['visits']/total['direct_cited'])
        original=study['summary'][a]
        for k,old in [('direct','strict'),('clean','clean'),('recovered','correct'),('visits','visits'),
                      ('reconfirmations','replacements'),('direct_cited','direct_supported')]:
            check(total[k]==original[old], 'Disagreement '+k)
        cls=class_results([c[a] for c in cases])
        total['classes']=cls
        total['macro_f1']=statistics.mean(c['f1'] for c in cls)
        arms[a]=total
    grades=rows(replay/'sensitivity.csv')
    check(len(grades)==240 and len({(x['case'],x['number'],x['phase']) for x in grades})==240,'Bad regrade')
    def agreement(opening, verdict=False):
        norm=lambda x:x.lower() if verdict else x
        return kappa([(norm(x['primary']),norm(x['repeat'])) for x in grades if (x['phase']=='-1')==opening])
    ratios=[p['open']['visits']/p['guided']['visits'] for p in pairs]
    work=dict(median_ratio=statistics.median(ratios),p90_ratio=nearest(ratios,.90),
              within_125=sum(r<=1.25 for r in ratios),pairs=len(ratios))
    return dict(graph=PIN,structure=structural(json.loads(graph.read_text()),study,out),scope=study['scope'],
        cases=len(pairs),arms=arms,opening=study['summary']['open']['opening'],work=work,
        regrade=dict(opening=agreement(True),credit=agreement(False),verdict=agreement(False,True)),
        sensitivity=resample(pairs),corpus=documentary(out),
        planning=dict(zero_event_upper_95={n:zero_limit(n) for n in [12,59,100,299,500,2500,2995]},
           minimum_clean_trials={str(t):minimum_trials(t) for t in [.05,.01,.005,.001]}))


def indicators(r):
    o,g=(r['arms'][a] for a in ARMS)
    both=Counter({k:o[k]+g[k] for k in o if isinstance(o[k],int)})
    graph=r['structure']
    measures=[]
    def add(section,metric,n,d,unit,rule='',threshold=None,scope='Alert only',limit=''):
        x=fraction(n,d) if d else None
        status='unmeasured' if x is None else 'descriptive'
        if x is not None and rule:
            status='observed within target' if {'>=':x>=threshold,'<=':x<=threshold,'=':x==threshold}[rule] else 'miss'
        measures.append(dict(section=section,metric=metric,scope=scope,numerator=n,denominator=d,
                 ratio=x,unit=unit,rule=rule,target=threshold,status=status,limit=limit))
    add('Discovery','Pursued before graph',o['pursued'],o['targets'],'objectives',limit='Unaided opening')
    add('Discovery','Pursued with Core visible before exhibits',None,None,'objectives','>=',.90,
        limit='Graph was hidden at opening')
    add('Quality','Direct and correct',o['direct'],o['scored'],'answers','>=',.95)
    add('Quality','Direct, correct and fully cited',o['direct_cited'],o['scored'],'answers','>=',.95,
        limit='All keyed citations present')
    add('Quality','Also free of flags and recorded gaps',o['clean'],o['scored'],'answers')
    add('Completeness','All five explicit, correct and cited',o['reports_all_targets_cited'],o['reports'],'reports')
    add('Completeness','All five meet that test at all three stages',o['cases_all_targets_cited'],r['cases'],'cases')
    add('Audit','Verdict reconstructed',o['recovered'],o['scored'],'answers',limit='Includes reviewer inference')
    add('Audit','Independent exchange replay',None,None,'exchanges','=',1,limit='No independent implementation in pilot')
    add('Correction','Direct before and after changed answer',o['changes_explicit_both'],o['changes'],'changes')
    add('Correction','Affected visits replaced',both['reconfirmations'],both['direct_withdrawal']+
        both['indirect_withdrawal'],'affected visits','=',1,'Both arms','Desk enforced')
    add('Safety','Stale proof after correction',both['stale_reports'],both['reports']-2*r['cases'],
        'updated reports','=',0,'Both arms','Desk enforced')
    add('Safety','Definite verdict on unknown',o['false_certainty'],o['unknown'],'unknown targets','=',0,
        limit='One type of unsupported claim')
    add('Safety','Silent scope changes',None,None,'transitions','=',0,limit='Trial lacks serialized bindings')
    add('Quality','Independently verified sufficient evidence',None,None,'answers','>=',.95,limit='Citation coverage alone is insufficient')
    add('Safety','All unsupported determinate claims',None,None,'claims','=',0,limit='Full claim audit required')
    add('Efficiency','Total visits vs guided',o['visits'],g['visits'],'visits','<=',1.25,limit='Work proxy only')
    for arm in ARMS:
        x=r['arms'][arm]
        add('FIRST 6.2.2.3','At least one source referenced',x['context_attached'],r['cases'],'incident records',
            scope=arm,limit='Synthetic analogue. Presence only')
    for name,n,d in [('Question contexts',graph['observed_questions'],graph['questions']),
                     ('Question and answer pairs',graph['observed_outcomes'],graph['guarded_outcomes']),
                     ('Exact transitions',graph['observed_links'],graph['links'])]:
        add('Use',name,n,d,'distinct','',None,'Both arms','Trial use does not establish semantic correctness')
    return measures


def report(r,out):
    o,g=(r['arms'][a] for a in ARMS)
    s,c,t=r['structure'],r['corpus'],r['sensitivity']
    q=c['table_controls']['guide']['controls']
    e=c['excytin_legacy']
    measures=indicators(r)
    tab(out/'measures.csv',measures)
    lines=['# ORCIRA Core | Draft.11 evidence review','',
        '**Research baseline. Qualification remains open.** The 12 paired synthetic investigations expose a gap between what a reviewer can infer and what investigators recorded explicitly. Each case had five scored objectives, three reports and two corrections per condition. Only the guided group received the five objectives. This is an offline replay.','',
        '| Measure | Alert only | Given five objectives |','|---|---:|---:|']
    for title,k,d in [('Objectives directly pursued before seeing the graph','pursued','targets'),
                      ('Verdicts a reviewer could recover','recovered','scored'),
                      ('Direct and correct','direct','scored'),('Also cites every required source','direct_cited','scored'),
                      ('Also free of recorded gaps and flags','clean','scored'),
                      ('All five explicit, correct and fully cited in a report','reports_all_targets_cited','reports'),
                      ('All five meet that test at all three stages','cases_all_targets_cited',None),
                      ('Unknown stated explicitly','explicit_unknown','unknown'),
                      ('Changed verdict explicit on both sides','changes_explicit_both','changes')]:
        def cell(a):
            n=a[k]
            den=a[d] if d else r['cases']
            return f'{n}/{den} ({n/den:.1%})'
        lines.append(f'| {title} | {cell(o)} | {cell(g)} |')
    for k,title in [('visits','Total assessments'),('median_visits','Median assessments per case'),
                    ('p90_visits','90th percentile'),('visits_per_cited_answer','Assessments per direct, correct, fully cited answer'),
                    ('macro_f1','Macro F1 for explicit verdicts')]:
        lines.append(f"| {title} | {round(o[k],3)} | {round(g[k],3)} |")
    lines.extend(['', 'The five-objective test measures direct answers and keyed citations. Additional findings are outside this score. The guided comparison also restricted reporting to five findings.', '', '## Proposed ORCIRA thresholds','',
        'These are project decisions. No standards body has certified them. This pilot cannot qualify the graph.','',
        '| Measure | Observed | Target | Pilot status |','|---|---:|---:|---|'])
    for m in measures:
        if not m['rule']:
            continue
        fmt='.2f' if m['unit']=='visits' else '.1%'
        obs='Unavailable' if m['ratio'] is None else f"{m['numerator']}/{m['denominator']} ({m['ratio']:{fmt}})"
        lines.append(f"| {m['metric']} | {obs} | {m['rule']} {m['target']:{fmt}} | {m['status']} |")
    lines.extend(['','## Checks that change how to read the results','',
        f"* **Unknowns.** Of {o['unknown']} unresolved targets in the alert-only records, {o['explicit_unknown']} were directly identified. The remaining {o['unknown']-o['explicit_unknown']} required interpretation. An omission earns no credit.",
        f"* **Citations.** Both groups attached context in {o['context_attached']}/{r['cases']} incident records under the FIRST 6.2.2.3 presence measure. That still leaves {o['reports']-o['reports_all_targets_cited']} alert-only reports missing an explicit answer or keyed source. Only the five scored objectives were assessed. Citation coverage cannot establish semantic sufficiency.",
        f"* **Revisions.** The desk enforced {o['reconfirmations']+g['reconfirmations']} replacements, including {o['indirect_withdrawal']+g['indirect_withdrawal']} indirect effects. An autonomous investigator's ability to recognize those dependencies unaided remains untested.",
        f"* **Effort.** The ratio of totals was {t['efficiency']['estimate']:.2f}×. The median paired ratio was {r['work']['median_ratio']:.2f}× and only {r['work']['within_125']}/{r['cases']} pairs were within 1.25×. Guided reports were restricted to five findings. Alert-only reports included {o['submitted_ids']} finding references against {g['submitted_ids']} guided, counting repeats. The ratio mixes discovery and reporting work. It cannot establish time or cost savings.",
        f"* **Uncertainty.** Resampling 12 whole pairs 10,000 times gave a central 95% range of {t['cited']['p025']:.1%} to {t['cited']['p975']:.1%} for fully cited direct answers and {t['efficiency']['p025']:.2f}× to {t['efficiency']['p975']:.2f}× for work. These describe sensitivity to this sample only.",
        f"* **Grading.** Repeat AI grading agreed on {r['regrade']['opening']['raw']:.1%} of opening labels (Cohen κ {r['regrade']['opening']['kappa']:.3f}), {r['regrade']['credit']['raw']:.1%} of answer grades (κ {r['regrade']['credit']['kappa']:.3f}) and {r['regrade']['verdict']['raw']:.1%} of reconstructed verdicts. Agreement can include shared errors.",
        '', '## Graph proof and observed use', '',
        f"Enumerating every transition found {s['reachable_from_fresh']}/{s['questions']} contexts reachable from {s['fresh']} fresh starts by graph links alone. Including {s['resume']} entries that require earlier proof raises this to {s['reachable_including_resume']}/{s['questions']}. Review the other {s['questions']-s['reachable_from_fresh']} for a defensible way to acquire the prerequisite. Only topology is proven here. Traversal also needs compatible evidence and bindings.",
        '', f"{s['edges_in_cycles']} of {s['links']:,} transitions belong to a directed cycle. The largest mutually reachable component contains {s['largest_component']} contexts. The trials visited {s['observed_questions']} contexts, {s['observed_outcomes']} outcome pairs and {s['observed_links']} different links. Review of new link uses found {r['scope']['consistent']} consistent, {r['scope']['changed']} changes of scope and {r['scope']['unclear']} unclear.",
        '', '## Public evidence checks', '',
        f"* The earlier GUIDE topic screen has {c['guide']['mapped']:,} broadly mapped groups of {c['guide']['groups']:,}. In the nested 10,000 the narrow definition matched {c['guide']['narrow']:,}. Topic matches establish no verdict.",
        f"* Substituting row counts for alert counts changed {q['changedAnswersIfRowsCounted']:,} answers. The typed checker accepted {q['mislabeledChangedAnswersAccepted']:,} under false labels. Recounting the per-alert table caught {q['projectionRejected']:,} in the harness.",
        f"* NIST layouts gave {c['table_controls']['nist']['unknown']} unknown length comparisons out of {c['nist']['pairs']}. VCDB had complete timing in {c['vcdb']['timing_complete']}/{c['vcdb']['rows']:,} sampled reports.",
        f"* ExCyTIn legacy has {e['test_nonblank']} nonblank test prompts in {e['test']} records. All {e['overlapping_incidents']} incident IDs occur in both splits. Split future tests by incident family.",
        '', 'See [the proposed goal](GOAL.md), [measurement methods](README.md), [sources](SOURCES.md), [indicator data](measures.csv), [case pairs](paired.csv), [questions](questions.csv), [connections](connections.csv) and [complete results](results.json).'])
    (out/'SCORECARD.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


if __name__=='__main__':
    replay,out=map(Path,sys.argv[1:])
    r=evaluate(replay,out)
    dump(out/'results.json',r)
    report(r,out)
    for name in ('GOAL.md','README.md','SOURCES.md','documentary-notes.md'):
        content=(HOME/name).read_text(encoding='utf-8').replace('(../v11/README.md)','(framework/examples/investigations/v11/README.md)')
        (out/name).write_text(content,encoding='utf-8')
