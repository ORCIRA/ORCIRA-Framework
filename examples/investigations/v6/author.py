"""Build the investigative graph from a pinned draft. Never rewrite earlier histories."""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / 'v5/shared/core.definition.json'
PIN = '1aacd8c89992c1caacf57a8fd785014206f138491d965f90867c9a1b3c16acb2'
VERSION = '4.0.0-draft.6'
PREFIX = 'urn:orcira:core:'
ACCOUNTING = {'handoff', 'unresolved-stop', 'findings-stop', 'restored-retention'}
EXTRA = {
    'controller': ['sessionId'],
    'mail-rule': ['ruleRevision'],
    'delivery': ['destinationId'],
    'bytes': ['fileVersion'],
    'production': ['resourceId', 'changeId'],
    'plan': ['planId', 'proposedAction'],
    'receipt': ['sourceId', 'receiptId'],
    'content': ['requestId', 'applicationId', 'destinationId', 'versionId'],
}
def short(x):
    return x.rsplit(':', 1)[-1]

def rule(q):
    return (q['metadata']['source']['references'] or [{}])[0].get('rule', short(q['id']))

def encode(value):
    return (json.dumps(value, ensure_ascii=False, separators=(',', ':')) + '\n').encode()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def source():
    raw = PARENT.read_bytes()
    if digest(raw) != PIN:
        raise ValueError('Unexpected draft.5 definition')
    return json.loads(raw)

def revise(q, text):
    q['prompt'] = q['proposition'] = text
    q['metadata']['source'].update(relationship='adapted',
        scope='Source wording is retained for provenance. Use this version’s predicate and bindings.')

def build():
    graph = source()
    questions = {q['id']:q for q in graph['questions']}
    primary = {q['metadata']['domain']:q['id'] for q in questions.values() if rule(q)=='primary-match'}
    independent = {q['metadata']['domain']:q['id'] for q in questions.values() if rule(q)=='independent-match'}
    excluded = {i for i,q in questions.items() if rule(q) in ACCOUNTING | {'refuted-stop'}}
    assert len(excluded)==85 and len(primary)==len(independent)==7
    graph['questions'] = [q for q in graph['questions'] if q['id'] not in excluded]
    graph['entryQuestionIds'] = [i for i in graph['entryQuestionIds'] if i not in excluded]+[PREFIX+'inventory']
    for q in graph['questions']:
        m = q['metadata']
        k = short(q['id'])
        if q['id'] not in graph['entryQuestionIds']:
            m.pop('resumePrerequisites', None)
        # Every direct observation must be tied to this visit and its own time bounds.
        m['assessmentEvidence'] = 'visit-bound'
        if k in EXTRA:
            for field in EXTRA[k]:
                q['parameters'][field] = dict(type='URI', required=True, bindsTo='subject:'+field)
        if k in {'Q159','Q161','Q184','Q190','Q223'}:
            revise(q, q['prompt'].replace('validated primary record', 'validated record'))
            m['title'] = m['title'].replace('primary classification','event classification')
        if k=='content':
            revise(q, 'Did the named application request specify transfer of this report to the stated destination?')
            m['title']='Requested transfer of a report'
            q['assessmentCriteria'] = dict(
                yes='The validated request identifies the report version, transfer operation and destination. Completion remains separate.',
                no='The complete request specifies a different report, operation or destination.',
                unknown='The body, report version, operation or destination cannot be resolved.')
        if k=='Q582':
            # The additional subject is the object of measurement, separate from the event proof.
            m['requiredContext'] = ['additionalSubjectId', 'metricId', 'unit', 'baselineId', 'observationId']
        if rule(q) in {'restored-hypothesis','hypothesis-test'}:
            m['requiredContext'] = ['hypothesisId','criterionId','alternativeId']
        if rule(q)=='restored-baseline':
            m['requiredContext'] = ['comparatorId']
        if rule(q)=='bounded-exclusion':
            m['requiresCoverageForYes'] = True
        if k=='inventory':
            m['requiredContext'] = ['manifestId', 'memberTest']
        if rule(q) in {'restored-corroboration','restored-baseline'}:
            m['validatedBasisForDeterminateAnswer'] = True
        if rule(q) in {'restored-corroboration','relation'}:
            m['independentOriginsForDeterminateAnswer'] = 2
    connections = []
    changes = {}
    for t in graph['transitions']:
        start, end = t['sourceQuestionId'], t['targetQuestionId']
        assert start not in excluded
        old = short(t['id'])
        if end in excluded:
            changes[old] = dict(action='retain-negative' if rule(questions[end])=='refuted-stop' else 'record',
                                target=short(end))
            continue
        a, b = rule(questions[start]), rule(questions[end])
        domain = questions[start]['metadata']['domain']
        if a=='restored-event-match' and b=='primary-validation':
            # Evidence about a related facet first motivates a search for the exact primary event.
            target = primary[domain]
            new = short(start)+'-yes-'+short(target)
            assert t['guardOutcome']=='yes'
            t.update(id=PREFIX+new, targetQuestionId=target, metadata={
                'replaces':old, 'leadBasis':'Identify the exact primary event in this scoped material before validating a selected primary record.'})
            changes[old] = dict(action='search-first', path=[new, short(target)+'-yes-'+short(end)])
        if a=='primary-match' and b=='independent-validation':
            i = independent[domain]
            new = short(start)+'-yes-'+short(i)
            connections.append(dict(id=PREFIX+new,sourceQuestionId=start,targetQuestionId=i,guardOutcome='yes',
                metadata={'leadBasis':'Look for the same event in a separately originating source. A copy cannot corroborate its original.'}))
            t['metadata']['requiresIndependentMatch'] = i
            changes[old] = dict(action='require-match', alternative=[new, short(i)+'-yes-'+short(end)])
        connections.append(t)
    for t in connections:
        # Carry a specific source event through a local follow-up. Other scopes need a declared link.
        src, dst = questions[t['sourceQuestionId']], questions[t['targetQuestionId']]
        same = src['metadata']['domain']==dst['metadata']['domain'] and set(src['parameters'])==set(dst['parameters'])
        t.setdefault('metadata', {})['scopeRule'] = ('same-event' if same and (rule(dst)!='primary-match' or rule(src)=='restored-event-match')
            and src['id']!=dst['id'] else 'linked-scope')
    graph['transitions'] = connections
    names = {short(t['id']) for t in connections}
    assert len(names)==len(connections)==804 and len(graph['questions'])==522
    assert all(set(v.get('path',v.get('alternative',[])))<=names for v in changes.values())
    m = graph['metadata']
    graph['title'] = 'ORCIRA Core investigation graph'
    graph['version'] = m['layers'][0]['version'] = VERSION
    m['derivedFrom']=dict(version='4.0.0-draft.5',sha256=PIN)
    m['composition']='Investigative questions only. A stopped lead has no case disposition. Keep each visit, assessment and external context reference independently addressable.'
    m['entryModes'] = dict(fresh='Start with explicit scope. An inventory also requires a bounded manifest and a member test.',
        resume='Cite active, matching findings for the same subjects, event, source record and interval.')
    m['assessmentEvidence'] = {'visit-bound':'Attach fresh observations to the current visit. Preserve source identity and distinguish the lead from the evidence supporting a conclusion.'}
    m['questionAliases'] = {k:v for k,v in m['questionAliases'].items() if PREFIX+v not in excluded}
    m['transitionAliases'] = {k:v for k,v in m['transitionAliases'].items() if v in names}
    return graph, changes

if __name__=='__main__':
    graph, changes=build()
    raw=encode(graph)
    target=HERE/'shared/core.definition.json'
    if '--check' in sys.argv:
        if target.read_bytes()!=raw:
            raise SystemExit('Draft.6 does not match the authoring rules')
    else:
        target.write_bytes(raw)
    print(VERSION, digest(raw))
