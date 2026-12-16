"""Reconcile the structural run, calibration, roster, and separate intake screen."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys
from guide_frame import require,HERE,digest
from calibration import verify


def report(out):
    verify()
    read=lambda p:json.loads(p.read_text())
    source=read(HERE/'data/intake.json')
    packets=read(HERE/'data/availability.json')
    g=read(out/'guide.json')
    graph=read(out/'structure.json')
    witnesses=read(out/'witnesses.json')
    links=read(out/'links.json')
    counts=read(out/'ledger.json')
    require(digest(HERE/'SOURCE-PLAN.md')==source['registration'],'Source plan differs')
    require([p['case'] for p in packets]==source['queue'] and len(set(source['queue']))==100,'Review queue mismatch')
    require(len(witnesses)==graph['contexts']==532 and len(links)==graph['edges']==1404,'Partial graph')
    require(len({q['id'] for q in witnesses})==len(witnesses) and len({e['id'] for e in links})==len(links),'Duplicate IDs')
    require(graph['misses']==len(read(out/'misses.json'))==0,'Graph discrepancy')
    require(all(x['tested']==x['passed'] for x in graph['counts'].values()),'Graph counter disagreement')
    require(graph['observedChecks']==sum(x['tested'] for x in graph['counts'].values()),'Checks missing')
    with (out/'guide-receipts.csv').open() as f:
        receipts=list(csv.DictReader(f))
    require([int(x['ordinal']) for x in receipts]==list(range(1,3001)),'Receipt sequence')
    last=g['nested'][-1]
    require([int(x['ordinal']) for x in receipts if x['raw']!='pass']==[1833],'Unexpected exceptions')
    require(all(x['grouped']=='pass' for x in receipts),'Grouped check failed')
    require(g['exceptions'][0]['ordinal']==1833 and last['qualified']==0,'Scope change')
    pairs=sorted(((t['displayGroups'],t['distinctChoices'],q['id'],a)
        for q in witnesses for a,t in q['guards'].items()),reverse=True)
    questions={q['id'].rsplit(':',1)[-1]:q for q in read(HERE.parent/'v11/shared/core.definition.json')['questions']}
    stops=[]
    for w in witnesses:
        q=questions[w['id']]
        rule=(q['metadata']['source']['references'] or [{}])[0].get('rule','specific finding')
        for a,t in w['guards'].items():
            if t['displayGroups']:
                continue
            if rule in ('restored-event-match','independent-match'):
                meaning='Missing record or evidence. Retain the event hypothesis until exclusion has its own basis.'
            elif rule=='bounded-exclusion':
                meaning='Limit exclusion to the proven scope.' if a=='yes' else 'Preserve the unresolved event hypothesis.'
            else:
                meaning='Close this proposition only.' if a!='unknown' else 'Record the evidence gap and what would resolve it.'
            stops.append(dict(context=w['id'],outcome=a,kind=rule,prompt=w['prompt'],criterion=q['assessmentCriteria'][a],
                              interpretation=meaning,review='Check for other due findings before concluding the investigation.'))
    require(len(stops)==graph['zeroOutgoing']-graph['noDirectButNewResume'],'Menu totals')
    with (out/'stops.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(stops[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(stops)
    readable=[p for p in packets if p['status']=='readable']
    docs=[p for p in packets if p.get('document_hash')]
    review=dict(stops_by_kind=dict(Counter(v['kind'] for v in stops)),stops_by_outcome=dict(Counter(v['outcome'] for v in stops)),
        reading_method=dict(Counter(p['method'] for p in packets)),availability=dict(Counter(p['status'] for p in packets)),pdfs=len(docs),
        distinct_bytes=len({p['document_hash'] for p in docs}),readable=len(readable),
        cues={k:sum(p[k] for p in readable) for k in ['date_cue','investigation_cue','uncertainty_cue']},
        all_three=sum(p['date_cue'] and p['investigation_cue'] and p['uncertainty_cue'] for p in readable),
        outcomes=len(pairs),groups_over_ten=sum(n>10 for n,_,_,_ in pairs),largest_menu=pairs[0])
    with (out/'lead-status.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['lead','case_commitment','attachment','evidence_permission','key_review','independence','credit'])
        for i,p in enumerate(packets,1):
            writer.writerow([i,p['case'],p['status'],'pending','pending','pending',0])
    (out/'intake-review.json').write_text(json.dumps(review,indent=2)+'\n')
    rows='\n'.join(f"| {s['n']:,} | {s['rows']:,} | {s['alerts']:,} | {s['patterns']:,} | {s['raw_pass']:,} | {s['grouped_pass']:,} |" for s in g['nested'])
    f=g['exceptions'][0]['failure']
    text=f"""# ORCIRA Core | First qualification checkpoint

**{counts['attempted']:,} of {counts['target']:,} independent investigations attempted.** The goal is active. This checkpoint establishes the comparison, tests the graph and screens potential evidence. No new blind investigation is claimed.

| Milestone | Current result |
|---|---:|
| Prospective leads for the first 100 | {len(packets)} |
| Letters retrieved | {review['pdfs']} |
| Letters with enough extractable text for initial screening | {review['readable']} |
| Cases admitted | {counts['admitted']} |
| Attempts with all matched reports returned | {counts['all_reports_returned']} |
| Final holdout | 500 planned, assignment pending |

## Where to improve the graph

**Help investigators choose their next question.** All {graph['contexts']} contexts have a structural example. Links from 98 fresh entries reach 213. An additional 245 require verified facts to enter directly and a further 74 follow those entries. All 247 conditional starts were exercised, including two also reachable via ordinary links. All 443 prerequisite slots were challenged individually.

Across {len(pairs):,} question and answer combinations, {graph['zeroOutgoing']} have no outgoing transition. In {graph['noDirectButNewResume']} of those examples the existing evidence suggests at least one new conditional question. The remaining {graph['zeroOutgoing']-graph['noDirectButNewResume']} have neither in that particular history. These results depend on the history supplied. They cannot identify a mandatory stop or guarantee that an analyst finds a relevant next step.

The [204 stops](stops.csv) include 112 specialized record matches and 12 independent-source checks, all with No or Unknown. Another 21 concern the seven tests for excluding an event within a bounded search. The remaining 59 concern specific findings. Keep these distinctions visible. For example, an unsuccessful independent search cannot establish that an event did not occur. Across the 204 examples there were 93 No, 89 Unknown and 22 Yes answers. These are classifications for review, not 204 missing edges.

In {review['groups_over_ten']} examples the menu had more than ten groups. The largest, {pairs[0][2]} answered {pairs[0][3]}, showed {pairs[0][0]} groups with {pairs[0][1]} distinct choices. Test a short evidence-based selection with all alternatives accessible and separate required findings from optional leads. Measure first-choice usefulness, missed material questions, time and extra visits. A smaller menu by itself earns no credit.

All {graph['observedChecks']:,} specified structural checks passed, including all 1,404 guarded connections. These are deterministic checks against generated examples. They cannot prove semantic correctness, field effectiveness or investigation independence.

## Calibration outside the goal count

Reaggregated {g['source']['total_rows']:,} Microsoft GUIDE v2 test rows into {g['source']['scoped_incidents']:,} organization and incident pairs from {g['source']['organizations']:,} organizations. The 3,000 selected groups represent different organizations. The two questions concern whether the export contains exactly one alert, and whether every alert has an Impacted marker. SQL counts were checked against regrouped evidence. The two projections share one upstream source. Each submitted exchange uses a synthetic clock.

| Nested panel | Evidence rows | Alerts | Coarse patterns | Original exchanges accepted | Grouped accepted |
|---:|---:|---:|---:|---:|---:|
{rows}

The largest pattern occurs {last['most_common']} times. Patterns describe entity types, roles and multiplicity grouped by alert. They do not identify campaigns. Of {last['n']:,} groups, {last['multi_alert']} had multiple alerts and {last['all_marked']:,} had markers in every alert. Mislabeling evidence row counts as alert counts changes {last['substituted_changed']:,} answers. Recounting the underlying groups catches those changes. A typed comparison alone accepts the false labels.

**Retain the failure in group 1,833.** Repeating full evidence bindings for 9,673 rows produced {f['nodes']:,} JSON values and {f['bytes']:,} bytes. The receiver limits are {f['limits']['maxNodes']:,} and {f['limits']['maxBytes']:,}. The check stopped on structure first. Using one distinct group per alert reduced that example to 2,954 alert members. The original projection and digest remain available for audit. No receiver limit was changed. Both findings and their input roles were preserved across all 3,000 comparisons. In {last['distinct_representations']:,} cases the representations differed. Identical pairs were checked once and compared byte for byte. Grouping is valid for these two questions only. Preserve row-level evidence for other tests.

## First 100 leads

The two official indexes have {source['ca_total']:,} California entries and {source['wa_total']:,} Washington notifications. Their {source['proposed_pairs']} proposed matches yielded {source['unique_pairs']} unambiguous pairs representing {source['one_per_organization']} distinct normalized organization names. Conservative event-date and organization clustering produced {source['components']} groups. The largest contained {source['largest_component']} pairs. Date coincidence may merge different events. Different dates can conceal a common provider.

Of the 100 shortlisted, {review['pdfs']} public notices were retrieved, {review['distinct_bytes']} had distinct file hashes, and {review['readable']} passed the final screen for extractable text. The first pass returned 89 readable files. One larger file was recovered on retry and four scans needed OCR. Six leads still lack an exact attachment match. {review['all_three']} readable letters contain cues about dates, investigation and uncertainty. Standard legal language can create all three. No letter was taken as ground truth. See the [review queue](lead-status.csv).

**Next decision.** Review event lineage, permission, original evidence and an independent key before admitting a case. Keep these source families out of the final holdout. If a packet supports only a document-level question, retain it as a component check. Publish misses and timeouts alongside successes.

[Protocol](PROTOCOL.md) · [Sources and matching](SOURCE-PLAN.md) · [Methods and reproduction](README.md) · [Graph checks](structure.json) · [Exchange results](guide.json) · [Progress](ledger.json)
"""
    (out/'REPORT.md').write_text(text)
    for p in ['README.md','PROTOCOL.md','SOURCE-PLAN.md']:
        (out/p).write_bytes((HERE/p).read_bytes())
    print(review)


if __name__=='__main__':
    report(Path(sys.argv[1]))
