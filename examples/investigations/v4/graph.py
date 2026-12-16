"""The definition is compiled once. The compiler has no scenario, response or tool input."""
import hashlib
import json
from collections import defaultdict

import semantic
from candidate import build, PREFIX, OUTCOMES, EFFECT
from consolidate import consolidate

VERSION = '4.0.0-draft.1'
PARENT = 'dc14750d4063e4a25ec1fe762accc1e6cb295b2c5d10360479b211a079522463'


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False) + '\n').encode()


def definition():
    parent = build(semantic.d, semantic.cn)
    if hashlib.sha256(encoded(parent)).hexdigest() != PARENT:
        raise ValueError('Review input changed')
    graph = consolidate(parent)
    meta = graph['metadata']
    graph['title'] = 'ORCIRA shared investigation graph'
    graph['version'] = meta['layers'][0]['version'] = VERSION
    meta['derivedFrom'] = dict(version=parent['version'], sha256=PARENT)
    meta['composition'] += (
        ' Aliases are lookup aids only. Keep the original definition and exact identifiers for replay.'
        ' Concurrent leads can have separate outcomes. Retain evidence lineage and individually scoped'
        ' findings before assessing a join. A handoff indexes all active findings, including unknowns.'
        ' A correction must trigger review of every affected dependent decision.')
    meta['entryModes'] = dict(fresh='Entry without prior evidence prerequisites.',
        resume='Entry requires the listed retained assessments in the same context.')
    questions = {q['metadata']['displayId']: q for q in graph['questions']}
    for q in graph['questions']:
        if q['metadata']['layerVersion']==parent['version']:
            q['metadata']['layerVersion']=VERSION

    original_count=len(graph['questions'])

    def fact(key, domain, title, prompt, fields, yes, no, unknown):
        if key in questions:
            raise ValueError('Duplicate question '+key)
        params = {field:dict(type='URI',required=True,bindsTo='subject:'+field)
                  for field in ['subject', *fields.split()]}
        params['window']=dict(type='timeContext',required=True,bindsTo='timeContext')
        q = dict(id=PREFIX+key,prompt=prompt,proposition=prompt,parameters=params,
            applicabilityCriteria='Resolve the exact subjects, period, source population and claim being tested.',
            assessmentCriteria=dict(yes=yes,no=no,unknown=unknown),
            evidenceRequirements=['Retain source identities, time bounds, evidence references, alternatives and gaps. '
                                  'Keep contrary observations and earlier versions. A gap cannot exclude an event.'],
            metadata=dict(title=title,displayId=key,domain=domain,archetype='correlate',layerId='public',
                layerVersion=VERSION,source=dict(relationship='shared',references=[],
                scope='Evidence assessment. No response, approval or authority is implied.')))
        questions[key]=q
        graph['questions'].append(q)

    fact('inventory','Application','Account for the population',
         'Is the population bounded and is the specified result established for every member?',
         'populationId inclusionRule disposition sourceId',
         'A complete bounded inventory has a supported positive or negative finding for each distinct member.',
         'The manifest demonstrably loses or duplicates a member, or contains incompatible active results for a member.',
         'Population coverage or at least one member result is unresolved. Retain the individual results and gaps.')
    fact('relation','Application','Trace an exact relationship',
         'Do independently sourced records establish this specific relationship between the two observations?',
         'leftId rightId relationKind discriminator',
         'Verified, separately originating records agree on the declared discriminators in compatible contexts.',
         'Reliable discriminators directly exclude this proposed relationship.',
         'The records are missing, copied, conflicting or compatible with other relationships. Time alone is insufficient.')
    fact('operator','Identity','Identify the operator',
         'Does independent evidence identify the person who performed this particular operation?',
         'operationId systemId operatorBasis',
         'Independent records distinguish one operator at the relevant time, including delegation and unattended alternatives.',
         'Reliable evidence positively establishes that the operation was unattended.',
         'Only an account, device, process or disputed assertion is available.')
    fact('behavior','Host','Test observed harm',
         'Does this artifact meet the specified adverse behavior criterion on the named system?',
         'artifactVersion systemId criterion alternative',
         'Attributed observations satisfy the defined behavior test and distinguish the named benign explanation.',
         'Complete observation under the stated conditions contradicts the criterion, without establishing general safety.',
         'A match, launch or reputation alone cannot resolve observed behavior or rule out a benign alternative.')
    fact('submitted','Application','Check a submission',
         'Was a submission accepted in this interaction?',
         'interactionId serviceId submissionKind',
         'An independently scoped service receipt establishes acceptance of the specified submission class.',
         'Complete records exclude acceptance during this interaction.',
         'A visit, sign-in or missing receipt cannot establish submission. Retain only the class and reference.')
    fact('difference','Application','Compare revisions',
         'Did the named fields differ between these two verified revisions?',
         'beforeId afterId fieldSet',
         'Both revisions have compatible provenance and at least one named field differs.',
         'The complete fields match across both authenticated revisions.',
         'The prior trusted version, current version, field meanings or custody is unresolved.')
    fact('stage','Application','Check a transaction stage',
         'Did this exact transaction reach the specified stage within the interval?',
         'transactionId revisionId stageId registerId',
         'The authoritative history identifies this transaction, revision and completed stage.',
         'Complete history positively excludes this stage in scope.',
         'A request or another stage cannot resolve this stage. Missing history leaves it open.')
    fact('assignment','Identity','Check assignment or delegation',
         'Was this account assigned or delegated to this party for the specified activity at that time?',
         'principalId partyId activity assignmentKind',
         'The effective assignment history identifies this party, activity and time.',
         'Complete effective records exclude the named assignment or delegation in scope.',
         'Conflicting or incomplete records cannot establish the assignment. Assignment alone cannot identify an operator.')
    fact('history','Application','Trace a change over time',
         'Did the specified state change occur in this interval, including changes later reversed?',
         'entityId stateKind transitionKind historySource',
         'An ordered history establishes the transition. Identify the first occurrence only with coverage of the preceding interval.',
         'Continuous authoritative history rules out the specified transition across the interval.',
         'Missing intervals, uncertain ordering or equal endpoint values cannot exclude an intermediate change.')
    fact('recoverable','File','Verify a recovery copy',
         'Does this verified recovery copy contain a readable instance of the required object version?',
         'objectVersion copyId criterion',
         'An independent read result and verified version comparison meet the recovery criterion.',
         'A reliable scoped check establishes an unreadable or nonmatching copy.',
         'Missing version provenance or a missing read test leaves recoverability unresolved.')
    fact('reconciled','Application','Reconcile the evidence',
         'Did the stated event occur after accounting for scope, shared sources and contradictory evidence?',
         'claimId evidenceSet scopeId',
         'A matching observation establishes occurrence and no unresolved authoritative counterevidence remains.',
         'Authoritative negative evidence covers the full scope without conflicting positives.',
         'The sources are inconclusive, contradictory or lack exclusion coverage. Copies count as one origin.')
    fact('comparison','Application','Compare matched populations',
         'Did the specified measure differ across these matched cohorts and intervals?',
         'cohortId measure unit baselineId method',
         'Comparable observations use consistent populations, counting rules, time bounds and units and differ.',
         'Comparable complete observations establish equal values on this measure only.',
         'Missing counters, different populations, unresolved clock error or unmatched intervals block comparison.')
    fact('stable','Application','Identify sustained recovery',
         'Can the first sustained recovery interval be established within this observation period?',
         'serviceId metricId populationId baselineId threshold minimumDuration',
         'A contiguous, comparable time series establishes a prior deviation and the first full qualifying interval.',
         'Complete follow-up after the deviation excludes any qualifying interval before the cutoff.',
         'A gap, incomplete duration, incompatible sample or clock uncertainty prevents identifying the first interval.')

    def lead(s,t,reason,guards=('yes',)):
        if s not in questions or t not in questions:
            raise ValueError(f'Unresolved endpoint {s} → {t}')
        for a in guards:
            graph['transitions'].append(dict(id=PREFIX+f'{s}-{a}-{t}',sourceQuestionId=PREFIX+s,
                targetQuestionId=PREFIX+t,guardOutcome=a,metadata=dict(independent=True,leadBasis=reason)))

    for s in ['part','mail-rule','Q155','Q150','Q136','Q348','Q362','Q493','Q85','session-action']:
        lead(s,'inventory','Identify the affected population and its boundaries.')
    for s in ['use','Q417','Q348']:
        lead(s,'operator','A named operation can have separate evidence of human control.')
    lead('use','behavior','Observed execution justifies checking a specific behavior and a benign explanation.')
    for s in ['Q5','Q152','Q356','Q348','Q493','Q82','read','Q346']:
        lead(s,'relation','A named observation and another source identify a specific possible link.')
    lead('relation','relation','A newly identified endpoint warrants a distinct relation check.',OUTCOMES)
    lead('relation','recoverable','A named object version has a recovery-copy lead independent of incident causation.',OUTCOMES)
    lead('relation','submitted','A bounded interaction can have acceptance records independent of attribution.',OUTCOMES)
    lead('Q5','difference','The message contains a disputed revision of an instruction.')
    lead('Q5','approval','A named instruction warrants a separate search of the appropriate approval record.')
    lead('Q5','stage','A transaction reference identifies an independently verifiable stage.')
    lead('Q136','approval','Examine a separately identified approval source for this grant.')
    for s in ['Q155','Q150']:
        lead(s,'assignment','A validated identity event raises a time-specific assignment or delegation question.')
        lead(s,'history','Historical activity or entitlement can be assessed on its own interval.')
    lead('Q150','coverage','A historical claim requires independent source coverage for its own period.')
    lead('Q136','history','The first effective change needs an ordered history.')
    lead('Q136','grant-used','Check actual use independently of grant creation.')
    lead('Q356','history','A session can have intermediate changes that endpoint snapshots miss.')
    lead('Q348','difference','Compare artifact versions across the custody boundary.')
    lead('Q348','recoverable','A particular affected version warrants a separate recovery-copy check.')
    for s in ['Q2','Q1']:
        lead(s,'reconciled','Join evidence about the exact event after accounting for separate observations.',OUTCOMES)
    lead('Q150','reconciled','Reconcile disputed evidence independently of the supported event.')
    lead('service-effect','comparison','Compare independent service measures for this population.',OUTCOMES)
    lead('service-effect','stable','Assess sustained recovery from comparable observations.',OUTCOMES)
    # One optional handoff per branch outcome. The handoff must index the whole investigation.
    for q in graph['questions'][original_count:]:
        lead(q['metadata']['displayId'],'handoff','Review the complete case, retaining every branch and open finding.',OUTCOMES)
    # A missing result in a secondary lead must never block a separate handoff.
    lead('Q492','handoff','Report the effect finding separately from disputed attribution.',OUTCOMES)
    verify(graph)
    return graph


def verify(g):
    questions = {q['id'] for q in g['questions']}
    assert len(questions)==len(g['questions']) and set(g['entryQuestionIds'])<=questions
    assert not g['dependencies'] and all(q['metadata']['layerId']=='public' for q in g['questions'])
    assert all(set(q['assessmentCriteria'])==set(OUTCOMES) for q in g['questions'])
    seen=set()
    adj=defaultdict(set)
    guards=defaultdict(set)
    for e in g['transitions']:
        s,a,t=e['sourceQuestionId'],e['guardOutcome'],e['targetQuestionId']
        assert s in questions and t in questions and a in OUTCOMES
        assert e['id']==s+'-'+a+'-'+t.removeprefix(PREFIX) and e['id'] not in seen
        seen.add(e['id'])
        adj[s].add(t)
        guards[s].add(a)
    assert all(x==set(OUTCOMES) for x in guards.values())
    assert all(PREFIX+f'{s}-{a}-{t}' in seen for s,t in EFFECT.items() for a in OUTCOMES)
    def walk(entries):
        active=set(entries)
        pending=list(entries)
        while pending:
            for t in adj.get(pending.pop(),set())-active:
                pending.append(t)
                active.add(t)
        return active
    assert walk(g['entryQuestionIds'])==questions
    assert not (set(PREFIX+x for x in g['metadata']['questionAliases']) & questions)
    assert all(PREFIX+k in questions for k in g['metadata']['questionAliases'].values())
    assert all(PREFIX+k in seen for k in g['metadata']['transitionAliases'].values())
    return len(walk([PREFIX+'Q1']))
