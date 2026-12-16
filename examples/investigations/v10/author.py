"""Derive the new investigation catalog and compile only its exact context pairs."""
from hashlib import sha256
from pathlib import Path
from catalog import short,triple,factor,compile_graph,analyze,rule,PREFIX as P
import json,sys
HOME=Path(__file__).resolve().parent
BASE=HOME.parent/'v9/shared/core.definition.json'
PIN='d1a4a9c456cf8d101e1acef856345e8eaac430d5668b54c5c4bcc29986766372'
VERSION='4.0.0-draft.10'
ANSWERS=('yes','no','unknown')
def baseline():
    raw=BASE.read_bytes()
    if sha256(raw).hexdigest()!=PIN:raise ValueError('Draft.9 differs from the tested graph')
    return json.loads(raw)
NEW={
 'quantity':('Application','Quantity at a cutoff','ledgerId populationId unitId cutoffId totalId',
    'Did the sum for this population equal the stated number of units as of this cutoff?',
    'Complete, deduplicated receipts, adjusted only for applicable corrections through the cutoff, sum to the proposed total.',
    'The complete, scoped and corrected total differs from the proposed total.',
    'Missing receipts, corrections, ordering, population mapping or incompatible units prevent a reliable sum.',
    'Sum the units in qualifying receipts. Count each receipt once. Keep the original rows and apply only corrections known at the cutoff. Do not infer unique items from quantities.'),
 'overlap':('Application','Shared members','leftSetId rightSetId identityRule',
    'Do these two populations share at least one member under the same identity rule?',
    'One verified key under the shared identity rule occurs in both populations.',
    'Complete comparable membership lists establish an empty intersection.',
    'Aggregate counts, missing members or ambiguous identifiers cannot resolve overlap.',
    'Tie both populations to comparable identifiers. A common name or a pair of counts cannot establish shared membership.'),
 'all-members':('Application','Universal claim','populationId criterionId',
    'Did every qualifying member of this population meet the specified condition?',
    'Every member of a nonempty, fully accounted qualifying population has a positive individual result.',
    'A verified qualifying member fails the specified condition, even if the roster remains incomplete.',
    'No confirmed exception exists but the qualifying population is empty, incomplete or has unresolved results.',
    'Define the unit first. For retries, use the same client and operation. A complete roster can include failures.'),
 'same-entity':('Application','Entity identity','leftId rightId entityKind identityRule',
    'Do the two observations identify the same underlying entity under the applicable identity rule?',
    'An authoritative mapping resolves both observations to the same stable key in the same namespace at the relevant times.',
    'An authoritative mapping resolves the two observations to different stable keys in a common namespace.',
    'Ambiguous lifetimes, reused names, incompatible namespaces or unmapped values leave identity unresolved.',
    'Compare object IDs across renames, source event keys across replicas or principal IDs across actions. Keep entity kinds distinct. Equal content or a shared account cannot establish human identity.')
}
def question(k):
    domain,title,fields,prompt,y,n,u,usage=NEW[k]
    params={f:dict(type='URI',required=True,bindsTo='subject:'+f) for f in ['subject',*fields.split()]}
    params['window']=dict(type='timeContext',required=True,bindsTo='timeContext')
    return dict(id=P+k,prompt=prompt,proposition=prompt,parameters=params,
        applicabilityCriteria='Identify the exact test, subjects, observation window and inclusion rules.',
        assessmentCriteria=dict(yes=y,no=n,unknown=u),
        evidenceRequirements=[usage,'Cite each decisive observation and its scope. Name the missing evidence when unresolved.'],
        metadata=dict(title=title,displayId=k,domain=domain,archetype='scope',layerId='public',layerVersion=VERSION,
          source=dict(relationship='shared',scope='Core investigation of a bounded factual proposition.',references=[]),
          assessmentEvidence='visit-bound',resultProfile=k,usage=usage,validatedBasisForDeterminateAnswer=True))
START={
    'relation':'Start from two specified observations and a falsifiable relationship. To evaluate one register under its own identity rule, use same-entity.',
    'reconciled':'Start with a named event claim and the evidence set to reconcile. Separate the event clock from the receipt clock.',
    'contribution':'Identify a measured effect, specific exposure, alternative and discriminator for the same population.',
    'coverage':'Identify the capture source, event class, scope and interval. Absence in a search does not establish coverage.',
    'history':'An ordered record of a particular entity may be assessed without assuming a preceding change.',
    'stage':'Identify the transaction, revision, stage and authoritative register independently.',
    'session-action':'Start from a specified action, session and service. Actor identity remains a separate test.'}
# A gate identifies what must be tied to this investigation before taking a lead.
BASIS={
 'relationship-test':'Identify the second observation, proposed connection and a discriminating record from a separate source. Mere proximity cannot support it.',
 'source-test':'Identify the proposed technical origin and an alternative. Require evidence that distinguishes them for this event.',
 'restored-hypothesis':'Name the tested proposition, a criterion and an alternative for this topic. Check the original evidence first.',
 'restored-temporal':'Identify distinct observed events and an explicit tolerance under two clock uncertainties.',
 'restored-identifier-relation':'Use two verified observations, the shared key type, its namespace and both validity intervals.',
 'restored-additional-impact':'Identify the second affected file separately and compare its own matched observations.',
 'restored-baseline':'Identify a validated event and an applicable comparator. An isolated match supplies neither.',
 'history':'Identify a specific state and ordered observations of the same entity in the interval.',
 'service-effect':'Map the affected observations to this service and a comparable measurement population.',
 'mail-rule':'Require the actual session and the specific rule revision before attributing rule creation.',
 'recoverable':'Identify the actual recovery copy and the required object version independently of any availability result.',
 'artifact-risk':'Bind the exact version to a stated test and alternative. A record of presence cannot settle capability.',
 'reconciled':'Identify the precise disputed claim, interval and evidence set. Keep the wider result intact when only a narrower interval is disputed.',
 'primary-match':'Name the specific record source and event to search. A related observation alone supplies no second confirmation.',
 'scope-bound':'Identify the proposed boundary, exclusion rule and observation interval from the evidence.',
 'received':'Bind the exact version, destination and attempt to the receipt being checked. Count empty content separately from an absent transfer.',
 'effective':'Identify the exact resource, state, access context and historical instant.',
 'inventory':'Require an independently bounded roster, inclusion rule, result and cutoff.',
 'commit':'Identify the operation, object and intended change in a final journal.',
 'effect-test':'Require the original population and a separately identified metric with comparable units and windows. A failed explanation alone supplies none.',
 'relation':'Identify both endpoints, the proposed relationship and a discriminator beyond timing. Preserve unresolved alternatives.',
 'hypothesis-test':'State the hypothesis, a resolving criterion and the competing explanation.',
 'restored-dependencies':'Identify both endpoints and the proposed direction of this dependency within scope. A classification result cannot establish a dependency.',
 'use':'Identify the version, process, system and operation independently of a disputed classification.',
 'grant-used':'Check an actual request decision for the named grant and resource. An effective permission alone cannot identify grant use.',
 'actor-test':'Specify the person, role and operation. An unattended run excludes a human executor. Separately evidenced roles such as authoring remain testable.',
 'threshold':'Require a specific person, activity, revision, unit and count. A system event alone contributes no personal actions.',
 'custody':'Identify the physical asset, transfer and parties. Shared labels alone cannot establish a handoff.',
 'lineage':'Specify the source assertion and alleged derivative record before checking provenance.',
 'order':'Require two identified event clocks and their uncertainty bounds to establish order.',
 'submitted':'Identify the interaction and receiving service independently of who initiated the request.',
 'comparison':'Identify the comparison cohort, common measure, sampling method and matched interval.',
 'stable':'Require a separately observed deviation, baseline and duration. Equal aggregate measurements cannot establish a recovery interval.',
 'delivery':'Bind the specific content revision and final destination to an independently identified delivery.',
 'coverage':'Identify a specific gap, source obligation or unresolved coverage question. An established outcome alone calls for no repeat search.',
 'approval':'Bind the exact activity, scope and interval to the named authorization source.',
 'payload':'Identify the transfer attempt independently and check the receiver. Traffic volume alone cannot establish payload arrival.',
 'member':'Select a material member of the bounded manifest and an individual observation distinct from the roster.',
 'controller':'Identify the specific session independently of the disputed account activity.',
 'distinct':'Specify the bounded population, event identity rule and proposed count. A copied record alone provides no total.',
 'bytes':'Identify both acquired versions and a source linking them before comparing bytes.',
 'content':'Identify this request, report, revision and destination independently of the missing handler record.',
 'quantity':NEW['quantity'][-1], 'overlap':NEW['overlap'][-1], 'all-members':NEW['all-members'][-1],
 'same-entity':NEW['same-entity'][-1]
}
RETIRED={'delivery-no-received':'A complete exclusion already settles receipt for this content in this interval. Start received separately for a later attempt, with its own window and evidence.'}
def build():
    g=baseline();meta=g['metadata']
    meta['derivedFrom']=dict(version=g['version'],sha256=PIN)
    meta['layers'][0]['version']=g['version']=VERSION
    qs={short(q['id']):q for q in g['questions']}
    for q in qs.values():q['metadata']['layerVersion']=VERSION
    for k in NEW:qs[k]=question(k)
    for k,why in {**START,**{k:v[-1] for k,v in NEW.items()}}.items():
        assert P+k not in g['entryQuestionIds']
        g['entryQuestionIds'].append(P+k)
        qs[k]['metadata']['entryBasis']=why
    qs['distinct']['metadata']['usage']='Count unique events after resolving aliases. To sum units across corrected receipts use quantity. To test shared items use overlap.'
    qs['inventory']['metadata']['usage']='Check that the roster accounts for every required result. Use all-members to ask whether all qualifying members passed.'
    qs['relation']['metadata']['usage']=START['relation']
    qs['operator']['metadata']['usage']='Keep the operator distinct from an account. Check separately whether different observations name the same principal or the same person.'
    qs['received']['metadata']['usage']='Verify a specific version at one destination for this attempt. A later retry needs its own scope.'
    qs['recovery']['metadata']['usage']='Assess the metric against the declared range. To call this a recovery first establish a deviation.'
    qs['coverage']['metadata']['usage']=START['coverage']
    edges={short(e['id']):e for e in g['transitions']}
    gates=set(json.loads((HOME/'conditions.json').read_bytes()))
    assert gates<=edges.keys()
    for k in RETIRED:del edges[k]
    meta['retiredTransitions']=dict(meta.get('retiredTransitions',{}),**RETIRED)
    for s,t in [('distinct','quantity'),('distinct','overlap'),('distinct','relation'),('distinct','same-entity'),
                ('inventory','all-members'),('lineage','same-entity'),('quantity','overlap'),
                ('relation','same-entity'),('same-entity','relation'),('same-entity','distinct')]:
        for a in ANSWERS:
            k=f'{s}-{a}-{t}'
            assert k not in edges
            carry=sorted(set(qs[s]['parameters'])&set(qs[t]['parameters'])-{'subject','window'})
            edges[k]=dict(id=P+k,sourceQuestionId=P+s,targetQuestionId=P+t,guardOutcome=a,
                metadata=dict(scopeRule='linked-scope',introduced=VERSION,activation='documented-link',independent=True,retainBindings=carry))
            gates.add(k)
    for k,e in edges.items():
        s,a,t=triple(e)
        typ=rule(qs[t])
        m=e['metadata']
        if k in gates:
            m['leadBasis']=BASIS.get(typ,qs[t]['metadata']['usage'])
            m['leadTest']=typ
        if typ=='restored-dependencies':m['leadBasis']=BASIS[typ]
    g['questions']=list(qs.values());g['transitions']=list(edges.values())
    return g
def generate(check):
    g=build()
    catalog=factor(g)
    rebuilt=compile_graph(catalog)
    assert rebuilt==g
    for name,obj in [('core.catalog',catalog),('core.definition',rebuilt)]:
        raw=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode()
        path=HOME/'shared'/(name+'.json')
        if check:assert path.read_bytes()==raw,'Graph drift at '+name
        else:path.write_bytes(raw)
        print(name,sha256(raw).hexdigest())
    print('Original',analyze(baseline()),'Revised',analyze(g))
if __name__=='__main__':generate('--check'in sys.argv)
