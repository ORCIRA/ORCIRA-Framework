"""Build one investigative definition from the immutable 8.1 research snapshot."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys

HOME = Path(__file__).resolve().parent
PIN = '6c45301d40c8e19998b8bb4a45b6012e9aa5f17fed4ad63b48dcd328c7ebc89b'
VERSION = '4.0.0-draft.9'
PREFIX = 'urn:orcira:core:'
ANSWERS = ('yes', 'no', 'unknown')
# Same title, parameters, criteria, source rule, prerequisite mode and continuations.
MERGE = {'Q76':'Q43', 'Q291':'Q235', 'Q371':'Q315', 'Q494':'Q461', 'Q495':'Q462',
         'Q496':'Q463', 'Q497':'Q464', 'Q514':'Q504', 'Q515':'Q505'}

def short(s):
    return s.removeprefix(PREFIX)

def family(q):
    return (q['metadata']['source']['references'] or [{}])[0].get('rule',short(q['id']))

def baseline():
    raw=(HOME.parent/'v8r1/shared/core.definition.json').read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('The frozen Core has changed')
    return json.loads(raw)

def signature(q):
    z=deepcopy(q)
    del z['id'],z['metadata']['displayId']
    for ref in z['metadata']['source']['references']:
        ref.pop('nodeId',None)
    return z

def triple(e):
    return short(e['sourceQuestionId']),e['guardOutcome'],short(e['targetQuestionId'])

def consolidate(g,qs):
    entries=set(map(short,g['entryQuestionIds']))
    edges={triple(e):e for e in g['transitions']}
    def canonical(k):return MERGE.get(k,k)
    def exits(k):
        return {(answer,canonical(target),meta['metadata']['scopeRule'])
                for (source,answer,target),meta in edges.items() if source==k}
    for old,new in MERGE.items():
        if (signature(qs[old])!=signature(qs[new]) or exits(old)!=exits(new)
                or (old in entries)!=(new in entries)):
            raise ValueError(f'Unsafe consolidation of {old}')
    md=g['metadata']
    md['questionAliases'].update(MERGE)
    md['questionAliases']={a:canonical(b) for a,b in md['questionAliases'].items()}
    md['retiredQuestions']={'plan':'A proposed response belongs outside the investigative definition.'}
    for k in [*MERGE,'plan']:
        del qs[k]
    g['entryQuestionIds']=[k for k in g['entryQuestionIds'] if short(k) in qs]
    for key,e in list(edges.items()):
        s,a,t=key
        if 'plan' in (s,t):
            del edges[key]
        elif s in MERGE or t in MERGE:
            target=edges[canonical(s),a,canonical(t)]
            md['transitionAliases'][short(e['id'])]=short(target['id'])
            del edges[key]
    aliases=md['transitionAliases']
    for old,next_id in list(aliases.items()):
        aliases[old]=aliases.get(next_id,next_id)
    return edges

# Prompts are short labels for a resolved subject and window. Criteria remain authoritative.
EVENTS={'Identity':'the specified account action','Host':'this process running on this host',
        'Network':'this communication between the two endpoints','Cloud':'this operation on the resource',
        'Email':'delivery of the message to this mailbox','Application':'the application handling this request',
        'File':'this file being present on this system'}
PROMPTS={
 'primary-match':'Do the examined records show {event} in this interval?',
 'independent-match':'Does a separately originating source record {event} in the same interval?',
 'primary-validation':'Can we verify the origin and meaning of the primary record of {event}?',
 'independent-validation':'Can we verify the origin and meaning of the independent record of {event}?',
 'hypothesis-test':'Does the validated evidence of {event} meet the test for this hypothesis?',
 'scope-bound':'Does the evidence support the proposed subjects and time bounds for {event}?',
 'relationship-test':'Do independent records link {event} to the named observation in the specified way?',
 'source-test':'Does the evidence support the proposed technical source of {event}?',
 'effect-test':'Did this metric change for the same population and units across comparable intervals?',
 'bounded-exclusion':'Can we rule out {event} throughout this interval?',
 'restored-event-match':'Does the evidence match every required identifier for this event in this interval?',
 'restored-provenance':'Can we verify where this record came from and what the event means?',
 'restored-baseline':'Does the validated event meet the stated operational baseline?',
 'restored-corroboration':'Do independent records agree on the specified detail of this event?',
 'restored-hypothesis':'Does the validated event meet the stated test after checking alternatives?',
 'restored-scope-bound':'Does the evidence support the proposed subjects and time bounds, including exclusions and gaps?',
 'restored-additional-entities':'Does the evidence place any named entity besides the original subject in scope?',
 'restored-dependencies':'Do verified endpoints and direction establish this upstream or downstream dependency?',
 'restored-identifier-relation':'Do both verified observations share the specified identifier in the relevant context?',
 'restored-temporal':'Are these observations within the stated tolerance after accounting for uncertainty in both clocks?',
 'restored-technical-source':'Does the distinguishing evidence support the proposed technical source over the alternatives?',
 'restored-behavior-pattern':'Does the validated event meet the stated behavior criterion after checking alternatives?',
 'restored-metric-change':'Did the same metric change for this population across comparable intervals using the same units?',
 'restored-additional-impact':'Did the same metric change for the additional subject across comparable intervals using the same units?'
}
GUIDANCE={
 'primary-match':'A record match starts a lead. Check source coverage and interpretation before excluding an event.',
 'independent-match':'Trace copies to their source. A second view of one record is one origin.',
 'primary-validation':'Tie the selected record to the specific event and its source clock.',
 'independent-validation':'Validate the independent record itself. Preserve any disagreement with the first source.',
 'hypothesis-test':'Keep competing explanations and define what would refute this one. A rejected hypothesis does not erase an event.',
 'scope-bound':'Document the included, excluded and unresolved subjects. Scope can be assessed before attributing a cause.',
 'relationship-test':'Identify both observations and the discriminator. Proximity alone cannot identify a relation.',
 'source-test':'Separate a service, process or device from the person who used it. Measure effects independently.',
 'effect-test':'Preserve the population, metric, units and two intervals. A change alone cannot establish cause.',
 'bounded-exclusion':'Require affirmative coverage across the entire interval. Preserve gaps as Unknown.',
 'restored-event-match':'Name the subject and record. A match in one channel need not establish the underlying event.',
 'restored-provenance':'Identify the original producer, selected event, clock and meaning of the field used.',
 'restored-baseline':'Use the same operation, population and conditions. A deviation is a lead.',
 'restored-corroboration':'Name the detail and both record origins. Exclude copies and later actions from corroboration.',
 'restored-hypothesis':'State a falsifiable criterion and an alternative. Assess scope even if this explanation fails.',
 'restored-scope-bound':'Preserve the complete subject identifiers, interval, exclusions and unresolved candidates.',
 'restored-additional-entities':'Record the disposition of the original subject separately. An incomplete search cannot establish no expansion.',
 'restored-dependencies':'Check both endpoints, direction and interval. A shared identifier alone cannot establish dependency.',
 'restored-identifier-relation':'Account for identifier reuse and mapping intervals. A shared value alone cannot prove common control.',
 'restored-temporal':'Record both clocks, offsets, uncertainty and tolerance. Coincidence alone cannot establish order or causality.',
 'restored-technical-source':'Name the technical origin, distinguishing evidence and alternative. Measure effects separately.',
 'restored-behavior-pattern':'Record the expected pattern and contrary observations. Evaluate effects independently.',
 'restored-metric-change':'Retain units, population, baseline and observation intervals. A change alone cannot establish cause.',
 'restored-additional-impact':'Keep the additional subject distinct from the original event and preserve the two comparison windows.'
}

def refine(q):
    k=short(q['id'])
    m=q['metadata']
    rule=family(q)
    m['layerVersion']=VERSION
    if rule in PROMPTS:
        topic=m['title'].split(': ',1)[-1].split(' · ')[0].replace('Api ','API ')
        prefix=(m['domain']+' / '+topic+' · ') if rule.startswith('restored-') else ''
        q['prompt']=prefix+PROMPTS[rule].format(event=EVENTS[m['domain']])
        m['usage']=GUIDANCE[rule]
        if rule=='restored-additional-entities':
            q['proposition']=q['prompt']
            q['assessmentCriteria']={
             'yes':'At least one additional named entity is supported by the scoped evidence.',
             'no':'The bounded population is completely accounted for and no additional entity qualifies.',
             'unknown':'No additional entity is confirmed and coverage or membership is incomplete or disputed.'}
            m['source']['relationship']='adapted'
            m['source']['scope']='The historical test now treats source exclusion and expansion separately.'
    else:
        if k=='recovery':
            q['prompt']=q['proposition']='Did this metric stay in the declared acceptable range throughout the follow-up interval?'
        if k=='approval':
            q['prompt']=q['proposition']='Does the named authorization record cover this exact activity, scope and time?'
            q['assessmentCriteria']['no']='A complete record excludes the activity or a complete search of the named register finds no matching authorization there.'
        protection={
          'approval':'Limit the result to the named evidence source. A missing entry cannot rule out another authorization source.',
          'operator':'Test whether a human operator can be identified. Use actor-test to assess one named candidate.',
          'use':'Separate download, automatic caching, preview, opening and execution. Bind each to a process and system.',
          'bytes':'Byte equality cannot establish how a file arrived. Verify the original part and client history separately.',
          'interaction':'Separate an automated fetch from personal interaction. Test acceptance independently.',
          'read':'A technical read alone cannot establish personal reading or identify the grant used.',
          'delivery':'Distinguish acceptance by an intermediary from receipt of the exact version by the final destination.',
          'recovery':'A return to service also needs a prior verified deviation. One successful check cannot fill a monitoring gap.',
          'service-effect':'Check comparability and keep individual outcomes separate from the aggregate.',
          'controller':'An assigned identity alone does not establish who controlled the session.',
          'relation':'Separate chronology from the evidence linking two observations.',
          'received':'Receipt alone cannot establish display, personal reading or further transfer.'}
        m['usage']=protection.get(k,m.get('usage') or q['evidenceRequirements'][-1])
    m['entryBasis']='The evidence must identify the subject, the test and the interval independently of its answer.'

# Each test isolates a proposition the older questions could only imply.
NEW={
 'part-trace':('Email','Delivered part to device','correlate',
  'messageId mailboxId revisionId partId attachmentId fileVersion systemId',
  'Did this delivered attachment produce this specific file instance on this system?',
  'A direct transfer or extraction trace links this delivered part to creation of the instance.',
  'The very same instance predates delivery or a complete trace excludes that origin.',
  'Equal bytes, a matching filename or a cached copy alone leave its origin unresolved.',
  'Identify the instance separately from its bytes. Bind the delivered revision, part and device.'),
 'artifact-risk':('File','Harmful capability','classify',
  'artifactVersion criterionId alternativeId analysisScope',
  'Does this exact artifact meet the stated harmful capability criterion under the tested conditions?',
  'Observed behavior or independently reproduced analysis meets the criterion and excludes the specified alternative.',
  'Complete assessment under these conditions refutes that criterion only.',
  'Reputation, a filename or an unverified alert alone cannot resolve the criterion.',
  'Keep local execution and capability separate. Test exposure even if the artifact assessment is inconclusive.'),
 'display':('Application','Visible content','impact','revisionId itemId systemId viewId',
  'Was this item of the specified revision visible on this system in this view?',
  'A view-specific observation establishes the item was visible during this interval.',
  'Complete observations exclude visibility of the item throughout the interval.',
  'Receipt, a background fetch or an initial viewport alone cannot resolve visibility for the entire interval.',
  'A view can mean a specific application presentation or a bounded set of loads. A display alone cannot prove personal reading.'),
 'actor-test':('Identity','Specific participant','attribute','personId operationId systemId roleId',
  'Did this person perform this specific role in the operation on this system?',
  'Two independent records distinguish the person in this role after accounting for delegation and automation.',
  'Affirmative evidence excludes this person from this role. Another participant alone need not exclude them.',
  'An account name, assignment or unidentified operator cannot resolve this particular person’s role.',
  'Specify the role, such as initiating or authoring. A negative result excludes only this person and role.'),
 'threshold':('Application','Minimum distinct items','scope',
  'personId objectId revisionId activityId unitKind thresholdId',
  'Did this person perform the specified activity on at least the stated number of distinct items of this revision during this interval?',
  'Verified, distinct items reach the minimum, even if additional activity is unresolved.',
  'Complete coverage bounds the total below the minimum.',
  'The confirmed minimum is below the threshold and missing evidence could change the answer.',
  'Use a positive count such as urn:orcira:count:5. Count each verified item once. Keep personal activity distinct from system events.'),
 'payload':('Network','Payload arrival','impact','transferId',
  'Did any payload bytes reach the receiving side of this particular transfer attempt?',
  'A receiving-side record confirms a positive payload count on this attempt.',
  'The complete, final receiving record for this attempt reports zero payload bytes.',
  'A sender count, connection, rejection code or incomplete receiving record alone cannot settle arrival.',
  'Exclude protocol overhead and other attempts. A positive count cannot establish the version or completeness.'),
 'order':('Network','Event order','correlate','leftId rightId',
  'Did the first event strictly precede the second after accounting for uncertainty in both clocks?',
  'The latest possible time for the first event is earlier than the earliest possible time for the second.',
  'The first event can only be simultaneous with or later than the second.',
  'Missing or overlapping clock bounds permit more than one answer.',
  'Use event times within a common observation window. Ingest order and simple proximity cannot establish sequence or cause.')
}

def new_question(k):
    domain,title,kind,fields,prompt,yes,no,unknown,note=NEW[k]
    params={f:dict(type='URI',required=True,bindsTo='subject:'+f) for f in ['subject',*fields.split()]}
    params['window']=dict(type='timeContext',required=True,bindsTo='timeContext')
    return dict(id=PREFIX+k,prompt=prompt,proposition=prompt,parameters=params,
        applicabilityCriteria='Identify each named subject, evidence scope and time interval before answering.',
        assessmentCriteria=dict(yes=yes,no=no,unknown=unknown),
        evidenceRequirements=[note,'Cite the original observations. Keep uncertain results tied to this precise test and interval.'],
        metadata=dict(title=title,displayId=k,domain=domain,archetype=kind,layerId='public',layerVersion=VERSION,
          source=dict(relationship='shared',scope='Core investigation of a bounded factual proposition.',references=[]),
          assessmentEvidence='visit-bound',resultProfile=k,usage=note,validatedBasisForDeterminateAnswer=True))

def extend(qs,edges):
    def add(src,tgt,why,answers=('yes',),scope='linked-scope'):
        for a in answers:
            if (src,a,tgt) in edges:
                continue
            edges[src,a,tgt]=dict(id=PREFIX+src+'-'+a+'-'+tgt,sourceQuestionId=PREFIX+src,
                targetQuestionId=PREFIX+tgt,guardOutcome=a,
                metadata=dict(leadBasis=why,scopeRule=scope,introduced=VERSION,retainBindings=[]))
    def same(s,t,note,answers=('yes',)):
        add(s,t,note,answers,'same-event')

    # An independently supported scope or effect does not rely on a positive attribution.
    for (s,a,t),e in list(edges.items()):
        if a!='yes':continue
        f,h=family(qs[s]),family(qs[t])
        if f in ('hypothesis-test','restored-hypothesis') and h in (
                'scope-bound','restored-scope-bound','restored-additional-entities','restored-dependencies'):
            same(s,t,'Assess the independently evidenced subjects and interval even when the proposed explanation fails.',('no','unknown'))
        if f in ('restored-technical-source','restored-behavior-pattern') and h in (
                'effect-test','restored-metric-change','restored-additional-impact'):
            same(s,t,'Compare independently measured effects. Attribution and the behavior pattern can remain unresolved.',('no','unknown'))
        if f in ('primary-validation','independent-validation') and h=='hypothesis-test':
            for i,b,j in list(edges):
                if i==t and b=='yes' and family(qs[j])=='scope-bound':
                    same(s,j,'Bound the investigated population directly from a validated event before settling on a cause.')
        if f=='primary-match' and h=='primary-validation':
            independent=next(j for i,b,j in edges if i==s and b=='yes' and family(qs[j])=='independent-match')
            same(t,independent,'Check a separate origin for this event if the first record cannot be trusted.',('no','unknown'))
        if f=='relationship-test' and h=='source-test':
            effect=next(j for i,b,j in edges if i==t and b=='yes' and family(qs[j])=='effect-test')
            same(s,effect,'The proposed link may fail while a measurable change remains. Test the original subject independently.',('no','unknown'))
            add(s,'relation','Independently check an alternative relationship between identified observations.',('no','unknown'))
    for k,q in qs.items():
        if family(q)=='restored-temporal':
            add(k,'order','Use the two identified event clocks to test direction separately from coincidence.',ANSWERS)
        if family(q)=='effect-test':
            add(k,'service-effect','A changed technical measurement can motivate a separate service check for an identified population.')

    # Parallel mail, artifact, user and device questions. Delivery can be verified independently.
    for s in ['Q154','Q147']:
        add(s,'part','Inspect the exact delivered revision for this mailbox and message.')
        add(s,'interaction','Trace a link in this message to a specific request. Check automated fetches separately.')
        add(s,'inventory','Use an independently bounded recipient list to check who received a copy.')
    add('part','part-trace','Map this part of the delivered revision to an observed device file instance.')
    add('part','display','A viewer may render the part without saving a local file. Identify the view, item and system.')
    add('part','artifact-risk','Use the independently identified version of this part for the stated capability test.')
    add('bytes','part-trace','An identical file may predate the message. Test the origin of the exact local instance.')
    add('bytes','artifact-risk','Apply a scoped capability test to the version identified by the byte comparison.')
    add('part-trace','use','Use process evidence to test what happened to this instance on the same system.')
    add('part-trace','display','Trace the same revision and system to an identified view of this part.')
    add('artifact-risk','use','Investigate the same version on a known device regardless of the capability result.',ANSWERS)
    add('artifact-risk','behavior','Compare the capability with behavior on an identified system. Keep the two environments separate.',ANSWERS)
    add('interaction','submitted','An identified request can have its own submission receipt even if the initiator is unresolved.',ANSWERS)
    for s in ['Q86','Q149']:
        add(s,'use','Bind the observed file version to a process and a particular operation on this system.')
        add(s,'artifact-risk','Analyze the identified file version separately from whether anyone used it.')
    add('use','Q2','Check for a process record on the same device using its process identifier.')
    add('use','Q3','Follow an independently identified flow linked to this process and system.')
    add('use','display','Test visibility of the exact content in a view on this system.')
    add('use','part-trace','Test whether the observed file came from a specific delivered attachment.')
    for s in ['Q151','Q156']:
        add(s,'use','Investigate which version this process used on its host and how.')
        add(s,'relation','Check parent and child process identities or a process to flow relationship with separate observations.')
    for s in ['Q152','Q82','delivery']:
        add(s,'received','Check receipt of the exact version at the named destination using independent transfer evidence.',
            ANSWERS if s=='delivery' else ('yes',))
    for s in ['received','read','use','display','operator']:
        add(s,'threshold','Test an independently identified person, activity, revision, minimum count and cutoff. A system event alone cannot establish personal activity.',('yes','unknown'))
    add('received','display','Look for a specific view of the received content. Receipt does not imply visibility.')
    add('read','display','Check the exact item and presentation separately from the object read.')
    add('operator','actor-test','Test a specific individual in a specific role. An unresolved identity can still allow an exclusion.',ANSWERS)
    for s in ['commit','asset-use','session-action']:
        add(s,'actor-test','A named participant can be tested for this operation separately from account assignment.')
    add('session-action','controller','Investigate who controlled this session independently of the account owner.')
    for s in ['Q153','Q83']:
        add(s,'commit','Check the final operation journal for the same operation and the specified object.')
        add(s,'effective','Look up the historical state on the same resource at the time in question.')
        add(s,'Q1','Identify a specific account action from the operation and independently check its source.')
    for s in ['Q188','Q223']:
        add(s,'effective','Test the effective state for this resource independently of the proposed explanation.',ANSWERS)
    add('read','grant-used','Identify the exact authorization decision, request, resource and grant. A read cannot establish grant use.')
    add('Q148','reconciled','Combine independent evidence about the same application event and declared scope.')
    add('order','relation','If two sources identify a proposed link, test it with a discriminator beyond timing.',ANSWERS)
    add('relation','order','Check the direction of an independently proposed sequence with bounded clock error.',ANSWERS)

# Values that name the same observation under different parameter names.
MAPPINGS={
 ('artifact-risk','use'):{'artifactVersion':'fileVersion'},
 ('use','behavior'):{'fileVersion':'artifactVersion'},
 ('bytes','artifact-risk'):{'fileVersion':'artifactVersion'},
 ('use','Q2'):{'systemId':'hostId'},
 ('Q156','use'):{'hostId':'systemId'},
 ('Q151','use'):{'hostId':'systemId'},
 ('part','display'):{'partId':'itemId'},
 ('part-trace','display'):{'partId':'itemId'},
}
# A new sign-in, cohort, custody hop or stage may legitimately change some fields.
EXCEPTIONS={('Q171','Q1'):{'identityAction'},('relation','relation'):{'leftId','rightId','relationKind','discriminator'},
 ('custody','custody'):{'fromParty','toParty','transferId'},('stage','stage'):{'registerId','stageId'},
 ('service-effect','comparison'):{'baselineId'}}
WHY={
 ('Q2','Q102'):'Corroborate this execution itself using the process identifier in a separately originating access trace. Treat subsequent accesses as separate events.',
 ('Q417','operator'):'Require an independently identified operation on this system. A file source alone does not identify the operator.',
 ('use','behavior'):'Test adverse behavior of this version on this system using separate observations. An open or preview need not involve execution.',
 ('Q5','bytes'):'Compare two independently acquired copies. A delivery record alone cannot establish part contents or provenance.',
 ('part','bytes'):'Identify this specific part by the mailbox, delivered revision and part locator before comparing bytes.',
 ('use','operator'):'Identify the exact operation on this system. Opening a file cannot identify the person behind it.',
 ('Q1','controller'):'Require a named session. A sign-in record cannot by itself identify the person in control.',
 ('session-action','actor-test'):'Map the session action to the specific operation, participant role and system. Assignment alone is insufficient.',
 ('mail-rule','delivery'):'A rule identifies only a possible route. Check a particular content item and destination using delivery evidence.',
 ('Q493','recovery'):'Check service observations only when the changed metric maps to this service and population.'
}

def specify(qs,edges):
    for (s,a,t),e in edges.items():
        m=e['metadata']
        shared=m['scopeRule']=='same-event'
        left,right=qs[s]['parameters'],qs[t]['parameters']
        fixed=(set(left)&set(right))-{'subject','window'}-EXCEPTIONS.get((s,t),set())
        if shared and left!=right:
            raise ValueError('Mismatched parameters on '+e['id'])
        if t in ('effective','grant-used') and 'resourceId' in fixed:
            # A policy on a collection may govern a distinct item in that collection.
            fixed.remove('resourceId')
            m['resourcePath']='same-or-evidenced-child'
            m['leadBasis']='Follow the same resource or a specific child identified in the source record. Verify the historical evaluation for that exact target.'
        if not shared:
            m['retainBindings']=sorted(fixed|set(m.get('retainBindings',[])))
        if (s,t) in MAPPINGS:
            m['bindingMap']=MAPPINGS[s,t]
        if (s,t) in WHY:
            m['leadBasis']=WHY[s,t]
        if not m.get('leadBasis'):
            if shared:
                m['leadBasis']=qs[t]['metadata']['usage']
            else:
                names=', '.join(k for k in right if k not in ('subject','window'))
                extra=('Timing alone is insufficient. ' if family(qs[s])=='restored-temporal' else '')
                m['leadBasis']=extra+'Identify a separate observation linking this event to '+names+'. '+qs[t]['metadata']['usage']
        if m.get('introduced')==VERSION:
            m['independent']=True
        # Scope and activation are explicit even for older, unlabelled transitions.
        m['activation']='same-observation-scope' if shared else 'documented-link'
        if m.get('requiresIndependentMatch'):
            m['activation']='prior-independent-record'

def apply_trial_findings(g,qs,edges):
    # A direct destination ledger, final journal or access decision can arrive
    # without a complete upstream history. Require its own scope and evidence.
    for k,note in {
        'commit':'Start from an identified operation, named object and specified change. Check its final journal entry.',
        'received':'Identify an exact version and destination. A unique receiving receipt can identify the transfer context.',
        'grant-used':'An authorization inquiry requires a specific grant, request and resource. Permission alone cannot establish use.',
        'payload':'A transfer receipt can be the first observation. Use its specific attempt identifier.'
    }.items():
        g['entryQuestionIds'].append(PREFIX+k)
        qs[k]['metadata']['entryBasis']=note
    def connect(s,t,reason,answers=ANSWERS):
        for a in answers:
            assert (s,a,t) not in edges
            edges[s,a,t]=dict(id=PREFIX+s+'-'+a+'-'+t,sourceQuestionId=PREFIX+s,
                targetQuestionId=PREFIX+t,guardOutcome=a,metadata=dict(
                 leadBasis=reason,scopeRule='linked-scope',introduced=VERSION,retainBindings=[]))
    for s in ('Q155','Q150'):
        connect(s,'commit','Check the final record for a specific operation and object linked to this identity event.',('yes',))
    connect('effective','grant-used','Check the actual decision for a named grant and request separately from the historical permission.')
    connect('payload','received','If the attempt identifies an exact version and destination, test completeness separately.')
    connect('received','payload','An incomplete or uncertain delivery may still have transferred bytes on this attempt.',('no','unknown'))
    connect('stage','payload','Link this transaction stage to its particular transfer attempt and receiving ledger.')
    connect('Q3','payload','Verify payload at the receiver for a specified attempt independently of the connection record.')
    connect('Q426','service-effect','Measure the affected service separately from process attribution. Supply the service and measurement population.')

def build(pilot=False):
    g=baseline()
    md=g['metadata']
    md['derivedFrom']=dict(version=g['version'],sha256=PIN)
    md['layers'][0]['version']=g['version']=VERSION
    policy=md['reviewPolicy']
    del policy['handoff']
    policy['directions']=[s for s in policy['directions'] if 'reviewPolicy.handoff' not in s]
    policy['directions'].append('Preserve the exact unresolved question, including subject, operation, interval and threshold. Never convert an unasked question into Unknown.')
    policy['navigation']='An answer makes a lead eligible only. Evidence for that lead must identify the next scope. Check each selected question independently. Other branches remain available.'
    qs={short(q['id']):q for q in g['questions']}
    edges=consolidate(g,qs)
    for q in qs.values():
        refine(q)
    for k in NEW:
        if k!='payload' or not pilot:
            qs[k]=new_question(k)
    # An isolated rule evaluation, file or pair of events may arrive first.
    starts=['rule-match','artifact-risk','order','display','threshold','actor-test','part-trace']
    g['entryQuestionIds'].extend(PREFIX+k for k in starts if PREFIX+k not in g['entryQuestionIds'])
    for t in ('bytes','Q2'):
        del edges['mail-rule','yes',t]
    extend(qs,edges)
    if not pilot:
        apply_trial_findings(g,qs,edges)
    specify(qs,edges)
    g['questions']=list(qs.values())
    g['transitions']=list(edges.values())
    return g

if __name__=='__main__':
    raw=(json.dumps(build(),ensure_ascii=False,separators=(',',':'))+'\n').encode()
    dest=HOME/'shared/core.definition.json'
    if '--check' in sys.argv:
        if dest.read_bytes()!=raw:raise SystemExit('Definition drift')
    else:
        dest.write_bytes(raw)
    print(VERSION,sha256(raw).hexdigest())
