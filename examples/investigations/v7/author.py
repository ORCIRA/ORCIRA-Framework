"""Build the single Core from the exact preceding release candidate."""
from hashlib import sha256
from pathlib import Path
import json, sys

BASE = Path(__file__).resolve().parent
PARENT = BASE.parent / 'v6/shared/core.definition.json'
PIN = 'b1e21203703a9c63a0c9caf8242373304292b4ff984f2ac8a347247693b83f21'
VERSION = '4.0.0-draft.7'
PREFIX = 'urn:orcira:core:'
ALL = ('yes','no','unknown')

def build():
    raw = PARENT.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError('Unexpected draft.6 definition')
    g = json.loads(raw)
    meta = g['metadata']
    meta['derivedFrom'] = {'version':g['version'],'sha256':PIN}
    g['version'] = meta['layers'][0]['version'] = VERSION
    meta['conclusions'] = ('Retain conclusions in the investigation record. Identify the exact claim, scope and uncertainty, '
        'all contributing assessments with their roles and direct exhibits, and any missing support. A lead alone proves no outcome.')
    nodes = {q['id'].split(':')[-1]:q for q in g['questions']}

    def add(k, title, fields, prompt, yes, no, unknown, evidence, domain='Application'):
        params = {v:dict(type='URI', required=True, bindsTo='subject:'+v) for v in ['subject',*fields.split()]}
        params['window'] = dict(type='timeContext',required=True,bindsTo='timeContext')
        q = dict(id=PREFIX+k,prompt=prompt,proposition=prompt,parameters=params,
            applicabilityCriteria='Identify the exact subjects, interval, source scope and test before answering.',
            assessmentCriteria=dict(yes=yes,no=no,unknown=unknown),evidenceRequirements=[evidence],
            metadata=dict(title=title,displayId=k,domain=domain,archetype='correlate',layerId='public',layerVersion=VERSION,
                source=dict(relationship='shared',references=[],scope='Investigation only. No service, authority or action is implied.'),
                assessmentEvidence='visit-bound',resultProfile=k))
        assert k not in nodes
        nodes[k]=q
        g['questions'].append(q)
        g['entryQuestionIds'].append(q['id'])

    add('member','Check one member','populationId memberId disposition sourceId',
        'Does this specific member meet the stated test during the inventory window?',
        'A current observation for this member establishes the tested property.',
        'A reliable current result explicitly excludes the property or a complete scoped list omits it.',
        'No current determination is possible. Record a failed query, no reply, stale result or conflict separately.',
        'Preserve one member ID, sample time or collection interval, status and source. A deadline does not turn silence into No.')
    add('lineage','Trace a copied assertion','sourceRecord derivedRecord assertionId',
        'Did the second record copy this specific assertion from the first?',
        'An import reference, traceable forwarding chain or equivalent provenance establishes derivation.',
        'An independent origin for that assertion is positively established.',
        'Similar text or time alone cannot identify the origin.',
        'Keep both record IDs and the original assertion. An import log can prove copying without corroborating the copied assertion.')
    add('distinct','Count distinct events','eventKind scopeId identityRule countClaim',
        'After grouping copies and resolving event identities, did exactly the stated number of events occur in this scope?',
        'A complete bounded source set and stable identifiers establish the exact proposed count.',
        'More distinct events are confirmed than proposed, or exhaustive records establish a different count.',
        'A gap or an ambiguous identity leaves the proposed count possible but unproved. Keep the confirmed lower bound.',
        'Record the target count, stable event keys, copy groups, unresolved observations and source coverage. A local ID needs its namespace.')
    add('custody','Establish a physical handoff','assetId transferId fromParty toParty',
        'Was this physical asset handed from the stated party to the stated recipient in this transfer?',
        'A contemporaneous transfer record or witnessed chain binds the physical identifier to both parties and this transfer.',
        'Reliable direct evidence contradicts the proposed handoff, or a complete custody record excludes it.',
        'An alias, account assignment, later sign-in, location or tag without a reliable physical binding cannot establish a handoff.',
        'Keep the transfer time, both parties, hardware identifier and any tag-to-serial history. Evaluate each transfer separately.','Host')

    def clarify(k, text):
        nodes[k]['evidenceRequirements'].append(text)
    clarify('read','State the exact object variant, audience and revision. A thumbnail read establishes only the thumbnail read.')
    clarify('coverage','Specify the event type, sources, filters, population and interval. A successful match does not establish complete coverage.')
    clarify('stage','Test queue acceptance, dispatch and other stages separately. A pending item with a missing page leaves dispatch unknown.')
    clarify('commit','Name the object actually committed. A queue item is a different object from its destination copy.')
    clarify('received','Require a transfer-bound version and immutable destination. A display name or byte count cannot identify either.')
    clarify('recoverable','A matching transfer digest alone cannot establish a subsequent readback from an identified recovery copy.')
    clarify('inventory','Retain a dated, evidenced disposition for each manifest member, including failures, silence and stale results. Preserve prior visits on refresh.')
    clarify('operator','A worker label alone cannot establish unattended operation.')
    clarify('stable','Report the earliest documented qualifying interval separately from the first actual one. A measurement gap may conceal an earlier recovery.')
    clarify('part','A transport trace naming one part does not certify a complete delivered revision.')
    clarify('assignment','This question concerns an account. Use custody to assess a physical transfer.')

    def link(s,t,why,outcomes=('yes',),carry=()):
        assert set(carry)<=set(nodes[s]['parameters']) & set(nodes[t]['parameters'])
        for answer in outcomes:
            g['transitions'].append(dict(id=PREFIX+f'{s}-{answer}-{t}',sourceQuestionId=PREFIX+s,
                targetQuestionId=PREFIX+t,guardOutcome=answer,metadata=dict(scopeRule='linked-scope',
                leadBasis=why,retainBindings=list(carry),introduced=VERSION)))
    for s in ('read','use','received','delivery','stage','commit','Q13','distinct'):
        link(s,'coverage','Identify the relevant sources, target event, population and period. Test collection independently of this answer.',ALL)
    link('coverage','reconciled','Reassess the explicit event using positives, contrary observations and the scope of any search. A coverage gap cannot exclude it.',ALL,('scopeId',))
    link('Q4','history','Use the ordered state journal for the same resource. Endpoints can conceal an intermediate change.')
    link('Q4','difference','Identify comparable authenticated revisions of the same resource and the fields at issue.')
    link('Q4','commit','Follow the named operation to its final journal entry.',carry=('operationId',))
    link('Q6','stage','Use the recorded transaction and revision to investigate one named stage.')
    link('Q6','controller','Follow an explicitly identified session only. A shared account does not identify a person.')
    link('Q6','relation','Test a specific association between the request and another observation with a typed discriminator.')
    link('commit','stage','Use the committed item and revision to identify the transaction. Test dispatch independently.')
    link('stage','stage','Check a different named stage for this same transaction and revision using fresh evidence.',('yes','unknown'),('transactionId','revisionId'))
    link('stage','received','Identify a specific transfer, content version and immutable destination. Dispatch does not guarantee receipt.',ALL)
    link('commit','received','A final operation linked to a transfer identifies a receipt to test. Preserve attempt and immutable destination.',('yes','unknown'))
    link('received','recoverable','Require an identified recovery copy related to this exact content version. Test its readability separately.')
    link('delivery','relation','Compare this delivery claim with a specific receipt. A mismatched receipt excludes only that relationship.',ALL)
    link('inventory','member','Choose a named member from the manifest. Preserve unresolved member results.',ALL,('populationId','disposition'))
    link('member','inventory','Use the same population and member test with a bounded manifest. Recheck the group after new evidence.',ALL,('populationId','disposition'))
    for s in ('Q1','Q155'):
        link(s,'relation','Follow a documented typed identifier to a separately sourced observation. Time alone is insufficient.')
    link('relation','custody','Check an explicit physical transfer using a serial or verified history. Identity alone cannot prove possession.',ALL)
    link('assignment','custody','A linked physical loan can be tested separately from account delegation.',('yes','unknown'))
    link('custody','custody','Follow the next documented transfer of this physical asset without overwriting the earlier finding.',carry=('assetId',))
    for s in ('Q5','Q6'):
        link(s,'lineage','Identify a possible copy of a specific assertion before counting origins.')
    link('relation','lineage','Inspect source derivation separately from independent agreement.',ALL)
    link('lineage','distinct','Evaluate the number of events over the bounded source set. Unresolved copies cannot inflate the lower bound.',ALL)
    link('Q13','distinct','Distinguish corroboration of one request from additional events in a defined population.',ALL)
    link('reconciled','distinct','Count occurrences only with a declared identity rule and source boundary.',ALL,('scopeId',))
    assert len({t['id'] for t in g['transitions']})==len(g['transitions'])
    return g

if __name__=='__main__':
    g=build()
    raw=(json.dumps(g,ensure_ascii=False,separators=(',',':'))+'\n').encode()
    target=BASE/'shared/core.definition.json'
    if '--check' in sys.argv:
        if target.read_bytes()!=raw:raise SystemExit('Draft.7 definition differs from its authoring rules')
    else:target.write_bytes(raw)
    print(VERSION,sha256(raw).hexdigest(),len(g['questions']),len(g['transitions']))
