"""Version the discovery and completion rules without changing the underlying topology."""
import json
import sys
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'v11'
sys.path.insert(0,str(HERE.parent/'v10'))
from catalog import short, factor, compile_graph

PIN='8bfef45a2e0e7ac218dc01e9377925aa5d46a197c8f1d9b94690c9ebe0146003'
VERSION='4.0.0-draft.12'


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def rules():
    # A signal is an explicitly observed, material issue. It is never an answer.
    # Each target is independently scoped and must be assessed on its own evidence.
    return [
        ('recipient-boundary','Q5 approval','Check the actual destination and the applicable approval separately.'),
        ('attachment-exposure','Q5 part','Check mailbox delivery and the attachment on the delivered revision.'),
        ('file-on-device','part-trace use','Connect the delivered part to a device, then check actual use of that version.'),
        ('artifact-harm','artifact-risk behavior','Separate harmful capability from observed behavior on the system.'),
        ('content-exposure','received field-present','Check which version arrived and whether that version contained the field.'),
        ('human-view','display','Determine what was visible to a person. An automated request is insufficient.'),
        ('session-attribution','session-action controller','Separate the session action from who controlled it.'),
        ('named-operator','actor-test','Require evidence that distinguishes a person from a service or shared account.'),
        ('authorization-use','effective grant-used','Separate the active permission from the authorization used.'),
        ('state-change','commit history','Distinguish an accepted change from an observed state change, including reversals.'),
        ('message-forward','mail-rule rule-match','Distinguish rule creation from a forwarding event.'),
        ('transfer-arrival','payload received','Check payload arrival and the identity of the delivered content.'),
        ('service-recovery','service-effect recovery','Compare against the baseline and verify the follow-up interval.'),
        ('population-coverage','inventory all-members','Account for all members and assess the condition for each.'),
        ('distinct-entities','entity-count','Count stable identities once even if a record repeats.'),
        ('distinct-events','distinct','Distinguish repeated observations from separate events.'),
        ('comparison-limit','exceeds','Compare the same unit, denominator, interval and population.'),
        ('common-members','overlap','Check the same identity rule across both sets.'),
        ('source-dependence','lineage','Check whether apparently different sources copied the same assertion.'),
        ('inconsistent-records','reconciled','Resolve the disagreement or record what remains unknown.'),
        ('incomplete-search','coverage','Record what the source could actually observe in the required interval.'),
        ('partial-completion','stage','Check the exact stage reached by the transaction.'),
        ('revision-change','difference','Compare the verified revisions and the named fields.'),
        ('physical-transfer','custody','Establish the actual handoff and its scope.'),
    ]


def policy(q):
    rule=(q['metadata']['source']['references'] or [{}])[0].get('rule')
    event=rule in ('primary-match','independent-match','restored-event-match')
    exclusion=rule=='bounded-exclusion'
    return dict(yes='Limit the finding to the verified scope and time.',
        no=('Report the search result. It cannot exclude the event.' if event else
            'Keep the underlying event unresolved.' if exclusion else
            'Identify the evidence that rules out this exact proposition.'),
        unknown='Name the missing or conflicting evidence and what would resolve it.',
        searchOnly=event, requiresExclusionBasis=exclusion)


def build():
    raw=(BASE/'shared/core.definition.json').read_bytes()
    require(sha256(raw).hexdigest()==PIN,'Baseline bytes changed')
    g=json.loads(raw)
    m=g['metadata']
    m['derivedFrom']=dict(version=g['version'],sha256=PIN)
    m['layers'][0]['version']=g['version']=VERSION
    signals=[]
    ids={short(q['id']):q['id'] for q in g['questions']}
    for key,targets,basis in rules():
        signals.append(dict(id=key,targets=[ids[k] for k in targets.split()],basis=basis))
    for q in g['questions']:
        q['metadata'].update(layerVersion=VERSION,findingPolicy=policy(q))
    def rule(q):
        return (q['metadata']['source']['references'] or [{}])[0].get('rule')
    labels={q['id']:rule(q) for q in g['questions']}
    conditions=[]
    for edge in g['transitions']:
        key={'yes':'primary-validation','no':'bounded-exclusion'}.get(edge['guardOutcome'])
        if (key and edge['metadata']['scopeRule']=='same-event' and labels[edge['sourceQuestionId']]=='primary-match'
                and labels[edge['targetQuestionId']]==key):
            why=('A matching record must have a verified origin and meaning.' if key=='primary-validation'
                 else 'An unsuccessful search leaves the event open until coverage supports exclusion.')
            conditions.append(dict(edge=edge['id'],basis=why))
    require(len({e['edge'] for e in conditions})==len(conditions)==14,'Expected two occurrence rules per domain')
    m['investigationRequirements']=dict(
        materialOccurrence=conditions,
        scope='One obligation per material question, complete subject bindings and time window.',
        activation='Record the evidence or alert that makes an issue material. A suggestion alone creates no obligation.',
        completion='Record a direct finding with current proof, an explicit unknown with a gap and reopening test, or a verified exclusion from scope.',
        revision='Preserve prior answers. Reassess all direct and transitive dependents before reuse.',
        navigation='Keep every eligible route available. Display outstanding questions separately.',
        signals=signals,initialOptionalGroups=3)
    return g


def emit(name,raw,check):
    p=HERE/name
    if check:
        require(p.read_bytes()==raw,'Regenerate '+name)
    else:
        p.write_bytes(raw)


def generate(check=False):
    g=build()
    catalog=factor(g)
    reconstructed=compile_graph(catalog)
    require(g==reconstructed,'Compilation changed graph')
    for name,obj in [('core.catalog',catalog),('core.definition',reconstructed)]:
        data=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode()
        emit('shared/'+name+'.json',data,check)
        pin=sha256(data).hexdigest()
        print(name,pin)
    # Bind the frozen receiver to this graph without weakening version checks or translating old records.
    for name in ('validate','routing','eligibility','evidence','fixtures'):
        s=(BASE/(name+'.mjs')).read_text()
        if name=='validate':
            require(s.count(PIN)==1,'Expected receiver pin')
            s=s.replace(PIN,pin).replace('draft.11 definition','draft.12 definition')
        if name=='routing':
            require(s.count('4.0.0-draft.11')==1,'Expected route guard')
            s=s.replace('4.0.0-draft.11',VERSION)
        if name=='evidence':
            s=s.replace("from './measures.mjs'","from '../v11/measures.mjs'")
        emit(name+'.mjs',('// Generated by author.py from the draft.11 receiver profile.\n'+s).encode(),check)
    print(len(g['questions']),len(g['transitions']),len(catalog['tests']),len(catalog['links']))


if __name__=='__main__':
    generate('--check' in sys.argv)
