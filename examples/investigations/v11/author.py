"""Compile the additive Core candidate from an immutable draft.10 definition."""
import json
import sys
from hashlib import sha256
from pathlib import Path

HOME = Path(__file__).resolve().parent
sys.path.insert(0, str(HOME.parent / 'v10'))
from catalog import PREFIX as P, short, factor, compile_graph, triple

PIN = '880d30c6331d29f84dab08dd1e278c830d4170881f960a1d8d31f246c63cc0f7'
VERSION = '4.0.0-draft.11'
NEW = {
    'entity-count': ('Distinct entities', 'populationId entityKind identityRule countClaim',
        'Does this population contain exactly the stated number of distinct entities?',
        'An exhaustive population with stable identity keys contains exactly the proposed count after grouping duplicates.',
        'Verified distinct members already exceed the count, or complete resolved membership establishes another count.',
        'Incomplete coverage or unresolved identities could change the answer.',
        'Name the entity kind and identity rule. Count an entity once across copies. Use distinct for events and quantity for sums.'),
    'partition': ('Group contribution', 'populationId groupId activityId',
        'Did any member of this group contribute to the measured activity in this interval?',
        'An exclusive and exhaustive allocation attributes at least one qualifying contribution to this group.',
        'Complete single-credit attribution under the same exclusive allocation gives this group zero qualifying contributions.',
        'Mixed membership, double counting or an incomplete allocation prevents reliable attribution.',
        'Confirm a complete disjoint allocation for this interval and activity. A group total cannot identify an individual.'),
    'exceeds': ('Strict comparison', 'leftMetricId rightMetricId unitId populationId',
        'Is the first measure strictly greater than the second for this population and interval?',
        'The lowest supported first value exceeds the highest supported second value.',
        'The highest supported first value is at most the lowest supported second value.',
        'The ranges overlap across the decision boundary or the units, scope or bounds are unresolved.',
        'Identify both measures, scale, units and inclusive bounds. Use a common denominator for shares. Equality is No.'),
    'field-present': ('Populated field', 'artifactId revisionId fieldId',
        'Does this exact artifact revision contain a populated value for the specified field?',
        'A verified value is present in the identified field of this artifact version.',
        'Complete verified coverage of this field in the specified revision establishes no populated value.',
        'A template, another revision, an incomplete search without a match or an unresolved field mapping is insufficient.',
        'Check actual stored values in the specified revision. An allowed schema or a preview alone cannot establish presence.')
}

# Each lead requires its own evidence. Values may be retained only when their roles match.
LINKS = [
    ('commit','y','difference','Identify the same object and a journal reference to comparable before and after revisions. State which fields to compare.'),
    ('Q4','y','stage','Map this operation to its transaction and revision in the register before testing a named stage.'),
    ('stage','y','effective','Bind the selected resource revision to its caller, effective policy and selection instant.'),
    ('effective','ynu','inventory','Identify the specific group predicate and the complete membership roster applicable at the evaluation instant. Check a named member only within that roster.'),
    ('inventory','ynu','entity-count','Identify a bounded roster, entity kind and stable key. Document unresolved members.'),
    ('same-entity','yn','entity-count','Use the same kind and identity rule in a separately identified population.'),
    ('entity-count','ynu','all-members','Compare the roster to individual outcomes in this population. A matching count alone cannot prove coverage.'),
    ('entity-count','yn','exceeds','Identify a compatible second count or bound for this same population and interval.'),
    ('quantity','ynu','exceeds','Identify an independently supported second amount with matching population, interval and units.'),
    ('partition','yn','exceeds','Bind the attributed amount and a comparable second measure to the same interval and population.'),
    ('overlap','u','partition','Where member lists are missing, check for exclusive allocation and single-credit records for the same activity.'),
    ('partition','u','overlap','If the allocation is ambiguous, identify independent membership keys for both sets.'),
    ('received','y','field-present','Identify the received artifact version and the production field to examine.'),
    ('stage','y','field-present','Use the same selected revision and identify the actual artifact and field.'),
    ('field-present','y','entity-count','Require stable subject identities in a bounded population represented by the populated field.'),
    ('difference','y','field-present','Identify one of the compared versions and examine the changed field in that version.'),
    ('field-present','u','coverage','Check whether the inspection covers this field in the actual production revision.')
]


def question(k):
    title, fields, prompt, yes, no, unknown, usage = NEW[k]
    params = {f:dict(type='URI',required=True,bindsTo='subject:'+f) for f in ['subject',*fields.split()]}
    params['window'] = dict(type='timeContext',required=True,bindsTo='timeContext')
    return dict(id=P+k,prompt=prompt,proposition=prompt,parameters=params,
        applicabilityCriteria='Identify the test, subjects, observation window and inclusion rules.',
        assessmentCriteria=dict(yes=yes,no=no,unknown=unknown),
        evidenceRequirements=[usage,'Cite decisive observations. For Unknown identify the missing proof and a reopening condition.'],
        metadata=dict(title=title,displayId=k,domain='Application',archetype='scope',layerId='public',layerVersion=VERSION,
            source=dict(relationship='shared',scope='Core investigation of a bounded factual proposition.',references=[]),
            assessmentEvidence='visit-bound',resultProfile=k,entryBasis=usage,usage=usage,validatedBasisForDeterminateAnswer=True))


def guidance(m):
    parts = ['Keep the event, subject and interval.'] if m['scopeRule']=='same-event' else [
        'Name the exhibit and discriminator connecting the observations.']
    if m.get('retainWindow'):
        parts.append('Keep the same measurement interval.')
    if m.get('requiresIndependentMatch'):
        parts.append('First establish an independent match at '+short(m['requiresIndependentMatch'])+'.')
    if m.get('retainBindings'):
        parts.append('Keep unchanged '+', '.join(m['retainBindings'])+'.')
    for old,new in m.get('bindingMap',{}).items():
        parts.append('Carry '+old+' into '+new+'.')
    if m.get('resourcePath'):
        parts.append('Keep the resource or cite the specific parent to child mapping.')
    if m.get('digitalAttribution'):
        parts.append('Keep the operation, system and event time. Require distinct attribution evidence.')
    parts.append('Assess the target independently.')
    return ' '.join(parts)


def build():
    raw=(HOME.parent/'v10/shared/core.definition.json').read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('Draft.10 changed')
    g=json.loads(raw)
    m=g['metadata']
    m['derivedFrom']=dict(version=g['version'],sha256=PIN)
    g['version']=m['layers'][0]['version']=VERSION
    m['evidenceDependencies']=dict(
        uses='Cite prior findings used as proof separately from navigation and direct exhibits.',
        supersession='Withdraw affected findings and transitively dependent answers from current use. Retain their historical versions.',
        resolution='Reassess with current evidence or leave unresolved. A change never determines a dependent answer by itself.')
    qs={short(q['id']):q for q in g['questions']}
    for q in qs.values():
        q['metadata']['layerVersion']=VERSION
    for k in NEW:
        assert k not in qs
        qs[k]=question(k)
        g['entryQuestionIds'].append(P+k)
    g['questions']=list(qs.values())
    for k, hint in {
        'distinct':'For people, devices or other entities use entity-count.',
        'overlap':'For an exclusive group attribution without individual keys, check partition.',
        'quantity':'For strict comparisons of amounts use exceeds.',
        'stage':'Use a new scope if the revision changes or the proposed observation aggregates revisions.',
        'same-entity':'When either endpoint changes, open a new comparison and cite the earlier findings as evidence.',
        'read':'A request, an automated render and a human viewing are separate tests. Check coverage for each.'
    }.items():
        qs[k]['metadata']['usage']+=' '+hint
    by_key={triple(e):e for e in g['transitions']}
    for source, guards, target, basis in LINKS:
        for code in guards:
            guard={'y':'yes','n':'no','u':'unknown'}[code]
            key=(source,guard,target)
            assert key not in by_key,key
            retain=sorted((qs[source]['parameters'].keys() & qs[target]['parameters'].keys())-{'subject','window'})
            by_key[key]=dict(id=P+'-'.join(key),sourceQuestionId=P+source,targetQuestionId=P+target,guardOutcome=guard,
                metadata=dict(scopeRule='linked-scope',introduced=VERSION,activation='documented-link',
                              independent=True,retainBindings=retain,leadBasis=basis,leadTest=target))
            if target=='exceeds':
                by_key[key]['metadata']['retainWindow']=True
    g['transitions']=list(by_key.values())
    for e in g['transitions']:
        e['metadata']['guidance']=guidance(e['metadata'])
    return g


def generate(check=False):
    g=build()
    catalog=factor(g)
    rebuilt=compile_graph(catalog)
    assert rebuilt==g
    for name,obj in [('core.catalog',catalog),('core.definition',rebuilt)]:
        raw=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode()
        path=HOME/'shared'/(name+'.json')
        if check:
            assert path.read_bytes()==raw, name
        else:
            path.write_bytes(raw)
        print(name,sha256(raw).hexdigest())
    print(len(g['questions']),len(g['transitions']),len(catalog['tests']),len(catalog['links']))


if __name__=='__main__':
    generate('--check' in sys.argv)
