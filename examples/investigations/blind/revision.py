"""Blind review revision. No packet, scenario, answer key or policy inputs."""
from hashlib import sha256
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / 'v4/shared/core.definition.json'
PIN = '83184cf1fd024a765d9676be6209536044d520d7f0ae312ecb2227df5462af39'
PREFIX = 'urn:orcira:core:'
VERSION = '4.0.0-draft.2'
ANY = ('yes','no','unknown')


def build():
    raw=BASE.read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('Unexpected parent definition')
    g=json.loads(raw)
    g['metadata']['derivedFrom']={'version':g['version'],'sha256':PIN}
    g['version']=g['metadata']['layers'][0]['version']=VERSION
    g['metadata']['composition']+=(
        ' Distinguish what happened from what a bounded evidence snapshot establishes.'
        ' A missing basis can defeat a completeness claim without refuting the underlying event.')
    def question(key,title,prompt,fields,yes,no,unknown):
        params={f:dict(type='URI',required=True,bindsTo='subject:'+f) for f in ['subject',*fields.split()]}
        params['window']=dict(type='timeContext',required=True,bindsTo='timeContext')
        g['questions'].append(dict(id=PREFIX+key,prompt=prompt,proposition=prompt,parameters=params,
            applicabilityCriteria='Identify a bounded subject, interval and test before assessing evidence.',
            assessmentCriteria=dict(yes=yes,no=no,unknown=unknown),
            evidenceRequirements=['Name input observations, source identities and scope. Preserve limits and counterevidence.'],
            metadata=dict(title=title,displayId=key,domain='Application',archetype='correlate',layerId='public',
              layerVersion=VERSION,source=dict(relationship='shared',references=[],
              scope='Independent evidence test. No action or permission follows.'))))
    question('sufficiency','Evidence sufficiency',
        'In this fixed evidence snapshot, is the stated evidence requirement met for every required item?',
        'snapshotId requiredSet requirement',
        'The complete named set meets the stated test. A supported negative counts when the test requires a known disposition.',
        'At least one identified required item demonstrably lacks the required support in this inspectable snapshot. An unknown result defeats a requirement for a known disposition. Keep the underlying finding unchanged.',
        'The snapshot, test or required population cannot be assessed, and no required failure can be established.')
    question('contribution','Causal contribution',
        'Did the proposed factor contribute to the measured change for this population during the interval?',
        'populationId effectId candidateId alternative discriminator',
        'Reliable evidence of exposure, timing and mechanism meets the declared causal discriminator against the named alternative. Retain possible other contributors.',
        'Reliable scoped evidence excludes the proposed contribution under the declared test. This does not identify a different cause.',
        'Only aggregate metrics, correlation or an allegation are available, or the effect, causal link or alternative remains unresolved.')
    def offer(source,target,basis,guards=('yes',)):
        for a in guards:
            g['transitions'].append(dict(id=PREFIX+f'{source}-{a}-{target}',
                sourceQuestionId=PREFIX+source,targetQuestionId=PREFIX+target,guardOutcome=a,
                metadata=dict(independent=True,leadBasis=basis)))
    offer('Q6','approval','A recorded request identifies an operation and a separate authorization source. Bind the exact request, scope and register.')
    offer('Q5','inventory','An independently identified distribution roster warrants per-recipient accounting regardless of the sampled delivery result.',ANY)
    offer('read','inventory','A separate manifest identifies expected destinations or objects. Do not infer their status from the read.',ANY)
    offer('inventory','sufficiency','A fixed snapshot can be tested for complete dispositions separately from each underlying event.',ANY)
    offer('operator','sufficiency','Test the evidence requirement for operator identification without asserting unattended operation.',ANY)
    offer('service-effect','contribution','A measured change and a named causal hypothesis warrant an independent discriminator and alternative.')
    for q in ('sufficiency','contribution'):
        offer(q,'handoff','Keep the evidence finding and limitations alongside every other lead.',ANY)
    return g


def encoded():
    return (json.dumps(build(),ensure_ascii=False,separators=(',',':'))+'\n').encode()


def reviewed():
    """Apply the second review without rewriting the sealed blind-round definition."""
    g = build()
    digest = sha256(encoded()).hexdigest()
    if digest != 'af09c762cc5d01a860a8798b703bcdab38961999e5eeac4b4eb500cdf98f5c18':
        raise ValueError('Unexpected blind-round definition')
    g['metadata']['derivedFrom'] = dict(version=VERSION, sha256=digest)
    g['version'] = g['metadata']['layers'][0]['version'] = '4.0.0-draft.3'
    g['metadata']['composition'] += (
        ' Record discovery and record validation answer questions about evidence.'
        ' To report an event, select a question that tests that event, with the actual'
        ' subject, interval and source. Do not substitute a matching record for an event.'
        ' Use a measured cutoff for strict ordering only when the timestamps are comparable.')
    for key, event in [('Q85','application handling the request'), ('Q86','file being present on the system')]:
        g['transitions'].append(dict(id=PREFIX+key+'-yes-reconciled',
            sourceQuestionId=PREFIX+key, targetQuestionId=PREFIX+'reconciled', guardOutcome='yes',
            metadata=dict(independent=True,leadBasis=(
                'Assess the '+event+' as a separate finding. Include conflicting evidence,'
                ' coverage and scope. A validated record does not decide the event.'))))
    return g


def reviewed_bytes():
    return (json.dumps(reviewed(),ensure_ascii=False,separators=(',',':'))+'\n').encode()


def final_graph():
    """A particular transfer or request is not the whole set or object history."""
    g = reviewed()
    digest = sha256(reviewed_bytes()).hexdigest()
    if digest != 'c225e4896e344162209e0f9a21f213a4592170a50c7ead38cd76c0cc24ef6fa7':
        raise ValueError('Unexpected retest definition')
    g['metadata']['derivedFrom'] = dict(version=g['version'], sha256=digest)
    g['version'] = g['metadata']['layers'][0]['version'] = '4.0.0-draft.4'
    history = next(q for q in g['questions'] if q['id'] == PREFIX+'history')
    history['metadata']['layerVersion'] = g['version']
    history['assessmentCriteria']['yes'] = (
        'An ordered history establishes the transition. Verified states before and after a gap,'
        ' an enforced rule and exclusions can also require at least one such transition inside'
        ' the interval. State the rule and exclude alternative explanations. Identify the first'
        ' occurrence only with coverage of the preceding interval.')
    history['assessmentCriteria']['unknown'] = (
        'The transition is neither established nor excluded. Missing intervals, uncertain'
        ' ordering or equal endpoint values cannot exclude an intermediate change.')
    history['evidenceRequirements'].append(
        'Bound the interval independently of any particular request. A necessary transition'
        ' alone does not identify its precise time, count or actor. Test attribution separately.')
    for source, target, reason in [
        ('received','inventory','A separate roster or manifest identifies the population. Account for it once, independently of this transfer outcome.'),
        ('commit','history','Independent history or state observations support a separate check for changes to a named object. Do not extend this operation result to other operations.')]:
        for guard in ANY:
            g['transitions'].append(dict(id=PREFIX+f'{source}-{guard}-{target}',
                sourceQuestionId=PREFIX+source, targetQuestionId=PREFIX+target, guardOutcome=guard,
                metadata=dict(independent=True,leadBasis=reason)))
    return g


def final_bytes():
    return (json.dumps(final_graph(),ensure_ascii=False,separators=(',',':'))+'\n').encode()


if __name__ == '__main__':
    folder = Path(__file__).resolve().parent / 'shared'
    folder.mkdir(exist_ok=True)
    for name, generate in [('blind',encoded), ('retest',reviewed_bytes), ('core',final_bytes)]:
        (folder/(name+'.definition.json')).write_bytes(generate())
