"""Build a separate, additive investigation draft. Never modify the pinned examples."""
from copy import deepcopy

PREFIX = 'urn:orcira:core:'
VERSION = '3.1.0-review.1'
OUTCOMES = ('yes', 'no', 'unknown')
EFFECT = {'Q417':'Q581','Q425':'Q492','Q426':'Q493','Q430':'Q509',
          'Q439':'Q506','Q440':'Q507','Q441':'Q508'}

def build(base, criteria):
    g = deepcopy(base)
    g['version'] = g['metadata']['layers'][0]['version'] = VERSION
    g['title'] = 'ORCIRA shared investigation graph (local review)'
    g['metadata']['composition'] += (
        ' Require the listed resume evidence at each entry. Independent follow-ups need their own stated basis,'
        ' new bindings and evidence. Reopening a lead requires a changed question, context, evidence or revision.'
        ' Retaining a finding ends only that branch. A handoff never asserts incident closure.')
    for q in g['questions']:
        k = q['metadata']['displayId']
        n = criteria.get(k, {})
        if n.get('resumePrerequisites'):
            q['metadata']['resumePrerequisites'] = n['resumePrerequisites']
        if k == 'receipt':
            q['metadata']['title'] = 'Log source and window'
        if k == 'controller':
            q['metadata']['title'] = 'Human control of session'
        if k == 'approval':
            q['metadata']['title'] = 'Scope of a named approval'
    # Retire one unproductive reciprocal edge, not the question or any past record.
    removed = PREFIX + 'mail-rule-unknown-controller'
    g['transitions'] = [e for e in g['transitions'] if e['id'] != removed]
    assert len(g['transitions']) == len(base['transitions']) - 1
    def node(k, domain, title, question, fields, yes, no, unknown, start=False):
        params = {f:dict(type='URI', required=True, bindsTo='subject:'+f) for f in fields.split()+['subject']}
        params['window'] = dict(type='timeContext', required=True, bindsTo='timeContext')
        g['questions'].append(dict(id=PREFIX+k, prompt=question, proposition=question,
            parameters=params, applicabilityCriteria='Resolve the named subjects, interval and evidence scope independently.',
            assessmentCriteria=dict(yes=yes, no=no, unknown=unknown),
            evidenceRequirements=['Retain records, provenance, method, coverage, competing interpretations and any conflict. A missing event alone cannot support exclusion.'],
            metadata=dict(title=title,displayId=k,domain=domain,archetype='correlate',
                layerId='public',layerVersion=VERSION, source=dict(relationship='shared',
                scope='Local investigative test. No action or authority follows from an answer.',references=[]))))
        if start:
            g['entryQuestionIds'].append(PREFIX+k)
    node('coverage','Application','Evidence coverage',
         'Could this source reliably record and return this event for the whole interval?',
         'sourceId eventKind scopeId',
         'Collection, retention, query and timing checks establish continuous coverage of the specified event and scope.',
         'A verified gap, filter or unsupported event class establishes a material blind spot.',
         'No adequate coverage audit is available, or material conflicts remain.')
    node('part','Email','Delivered attachment',
         'Did this delivered message revision include this attachment?',
         'mailboxId messageId revisionId partId',
         'An authenticated delivered copy or its complete part inventory contains the identified part.',
         'A complete inventory for this exact delivered revision excludes the part.',
         'Only a sender copy, a different revision or an incomplete inventory is available.')
    node('interaction','Application','Human interaction',
         'Did a person initiate this request through the specified link in the delivered message?',
         'messageId linkId requestId',
         'A discriminating client interaction and request trail tie this link to a human gesture and exclude a preview.',
         'The identified request is positively traced to an automated fetch or a different origin.',
         'Link mapping, initiator or request context is unresolved. A destination match alone is insufficient.')
    node('confirmation','Application','Independent confirmation',
         'Did the named party independently confirm this exact instruction?',
         'partyId instructionId revisionId',
         'A separate trusted channel identifies the party and confirms the full instruction revision.',
         'The independently verified party explicitly rejects this exact revision.',
         'Confirmation is missing, comes from the disputed channel or covers a different instruction.')
    node('rule-match','Email','Rule applied',
         'Did this active rule revision cause the specified forwarding attempt for this message?',
         'ruleRevision messageId destinationId',
         'A verified rule evaluation and queue record tie this version to the attempt for this message and destination.',
         'Complete evaluations exclude this version as the cause of the identified attempt.',
         'A rule or queue entry alone does not establish evaluation, version, match or causation.')
    node('use','File','Exact artifact use',
         'Was this file version used in the specified way by this process on this system?',
         'fileVersion systemId processId operation',
         'Independent provenance links the exact version to the completed specified operation by the process.',
         'An authoritative complete trace excludes this operation or establishes that it was blocked before completion.',
         'A matching name, file presence, launch request or incomplete audit alone cannot establish use.')
    node('session-action','Identity','Activity in a session',
         'Does the recorded action belong to the specified session?',
         'sessionId actionId serviceId',
         'Independent session and service records agree on a unique scoped transaction, chronology and session.',
         'Reliable discriminators bind this action to a different session or preclude the proposed link.',
         'Attribution is missing or ambiguous. An account match or shared address is insufficient.')
    node('effective','Cloud','Effective state',
         'Was the specified setting or permission in effect on this resource for this access context at the stated instant?',
         'resourceId accessContext stateId instantId',
         'A verified historical evaluation or complete state reconstruction resolves all applicable controls and confirms the state.',
         'The same complete evaluation establishes an incompatible state at that instant.',
         'An intended change, an isolated write response or a current snapshot alone cannot establish the effective state.', True)
    node('grant-used','Identity','Grant used',
         'Did the authorization decision for this operation rely on this specific grant?',
         'grantId requestId resourceId',
         'A verified decision or equivalent complete evaluation names the grant used for this request and resource.',
         'The decision excludes this grant or identifies the complete set of other grants used.',
         'Grant existence, eligibility or a later operation alone is insufficient to identify the deciding grant.')
    node('commit','Application','Operation completed',
         'Did this operation commit the specified change to the named object?',
         'operationId objectId changeId',
         'A final system-of-record entry ties this operation to the committed change. A later reversal is separate.',
         'The authoritative history establishes final rejection or abort before commit for this exact operation.',
         'A request, a queue receipt, incomplete records or ambiguous final status cannot establish commit.')
    node('received','Network','Content at destination',
         'Did this exact content version reach this destination in this transfer context?',
         'contentId destinationId transferId',
         'An authenticated receipt or independent complete transfer trace ties the version to the destination and transfer.',
         'Complete scoped records exclude receipt of that version for this transfer.',
         'A connection, a queue entry or a byte count alone cannot identify the content or confirm receipt.')
    node('service-effect','Application','Service performance',
         'Did the declared service metric change for this population compared with the baseline?',
         'serviceId populationId metricId baselineId',
         'Reliable comparable aggregate observations with consistent units, denominators and bounded windows differ.',
         'Reliable comparable observations show no change on the declared measure for the same population.',
         'A single request, inconsistent populations or unreliable counters cannot establish the comparison.', True)
    node('recovery','Application','Sustained recovery',
         'Did the measured service return to the declared acceptable range for the full follow-up period?',
         'serviceId populationId metricId criterionId followupId',
         'Comparable validated observations cover the full follow-up and remain inside the prespecified range.',
         'A reliable out-of-range observation contradicts sustained recovery for that period.',
         'Follow-up, coverage, metric, population or recovery threshold is incomplete or conflicting.')
    def link(s, a, t, why):
        g['transitions'].append(dict(id=PREFIX+'-'.join((s,a,t)),sourceQuestionId=PREFIX+s,
            guardOutcome=a,targetQuestionId=PREFIX+t, metadata=dict(leadBasis=why,independent=True)))
    def offer(s,t,why,answers=('yes',)):
        for a in answers:
            link(s,a,t,why)
    for s,t in EFFECT.items():
        offer(s,t,'Measure the effect on its own evidence even when attribution fails.',('no','unknown'))
    for i in range(1,8):
        offer('Q'+str(i),'coverage','Check the named source independently of its search result.',('no','unknown'))
    for s,t,why in [
        ('Q1','Q157','Reconcile separately originating records of a named authentication event.'),
        ('Q1','Q43','A privileged operation identifies the grant to investigate.'),
        ('Q2','Q102','A process has identified data-access records to corroborate.'),
        ('Q150','controller','An independently validated session can raise the same human-control question.'),
        ('Q82','approval','A validated independent connection identifies activity to compare with a register.'),
        ('Q5','part','A specific part of a delivered revision is in question.'),
        ('part','bytes','Compare this part with a distinct acquired copy.'),
        ('Q5','interaction','The delivered copy contains a named link with a candidate request.'),
        ('Q5','confirmation','An instruction in the message is disputed.'),
        ('Q5','commit','There is a separate transaction record to investigate.'),
        ('mail-rule','rule-match','An identified message and destination may be affected.'),
        ('bytes','use','An execution or open record may involve this exact file.'),
        ('Q86','use','Identify actual use separately from file presence.'),
        ('Q346','use','Test the completed operation independently of a linked request.'),
        ('Q364','effective','Evaluate resource state independently of the proposed change.'),
        ('Q223','effective','A claimed setting may differ from its effective state.'),
        ('Q136','effective','Distinguish a grant event from effective access.'),
        ('Q155','session-action','Check a specific operation associated with the session.'),
        ('Q150','session-action','Check a specific operation associated with the session.'),
        ('Q6','commit','Processing a request and committing a change are separate events.'),
        ('Q6','grant-used','A decision record may identify a particular grant.'),
        ('read','received','Name a candidate transfer and destination independently of a network log.'),
        ('Q362','received','A specific copy has a named receiving volume.'),
        ('Q3','received','Test delivery of an identified object independently.'),
        ('Q82','received','Check destination receipt after independent confirmation of a connection.'),
        ('Q509','recovery','A changed service measure warrants a bounded follow-up.'),
        ('Q493','recovery','A changed host measure warrants an independent service check.'),
        ('Q6','service-effect','Check the affected population separately from the sample request.'),
        ('Q417','approval','The specified file operation may have a scoped approval.'),
        ('receipt','coverage','Identify collection gaps independently of a receipt.'),
    ]:
        offer(s,t,why)
    offer('Q184','use','Determine what used the actual artifact even if it does not match the expected build.',('no','unknown'))
    offer('Q188','effective','Disproving one write does not establish historical state.',('no','unknown'))
    offer('Q364','grant-used','A disputed relationship can motivate a separate decision-record check.',('unknown',))
    offer('Q171','Q1','A different outcome warrants its own sign-in search and interval.')
    offer('Q85','effective','Evaluate the entitlement for the identified operation.')
    offer('Q1','approval','Compare this session or grant with a separately identified register.')
    # These are independent inquiries, irrespective of the previous answer.
    for s,t,basis in [
        ('effective','read','An identified object and access context justify checking for an actual read.'),
        ('rule-match','received','Check the specified copy and destination separately from rule evaluation.'),
        ('confirmation','commit','Check the independent transaction history, including disputed instructions.'),
        ('session-action','commit','Inspect final state independently of who acted.'),
        ('service-effect','recovery','Follow-up observations must cover a declared period.'),
    ]:
        offer(s,t,basis,OUTCOMES)
    for q in g['questions'][len(base['questions']):]:
        offer(q['metadata']['displayId'],'handoff','Retain this lead alongside every sibling and revision. This is optional.',OUTCOMES)
    # Read evidence does not require a prior identity record.
    g['entryQuestionIds'].append(PREFIX+'read')
    return g
