"""Extend a pinned Core. One set of prompts and machine rules for both readers."""
from hashlib import sha256
import json
from pathlib import Path
import sys

HOME=Path(__file__).resolve().parent
PIN='495c8613b977321f1cadbc9f46946bc60eb69ad654475e21909805cb82e45994'
VERSION='4.0.0-draft.8'
PREFIX='urn:orcira:core:'
ALL=('yes','no','unknown')

def build():
    parent=(HOME.parent/'v7/shared/core.definition.json').read_bytes()
    if sha256(parent).hexdigest()!=PIN:raise ValueError('Unexpected draft.7 parent')
    graph=json.loads(parent)
    metadata=graph['metadata']
    metadata['derivedFrom']=dict(version=graph['version'],sha256=PIN)
    graph['version']=metadata['layers'][0]['version']=VERSION
    nodes={q['id'].split(':')[-1]:q for q in graph['questions']}
    metadata['reviewPolicy']={
        'decisionUnit':'one scoped proposition or one inventory snapshot',
        'default':'retain',
        'directions':[
            'Start at the most specific eligible question the evidence supports. Use a fresh entry for an unrelated lead.',
            'Record the claim, result, why and direct exhibits. Cite all contributing visits in the conclusion. A new fact or separate event needs its own scope.',
            'Stop a lead when the answer is adequate for the evidence. Follow a link only to resolve a distinct, material question. Avoid repeating the same conclusion in another form.',
            'For a roster use one inventory per population, test and time. Keep a dated, cited row for every known member. Open a separate member visit only for a new question or new evidence.',
            'For an asset, distinguish handoff, observed use and operator. A name on a receipt does not establish who used the item.',
            'If evidence runs out, record Unknown with the missing fact and what would reopen this lead. Preserve other branches. Never work around a missing premise with an unrelated question.'
        ],
        'inventory':dict(question='inventory',rowFields=['member','time','a','refs','basis'],
                         separateVisitWhen=['changed evidence','different test','different window'],
                         batchBy=['populationId','disposition','window'],countRowsSeparately=True),
        'unknown':dict(default='pause-lead',required=['gap','reopen'],affects='current lead only',
                       resume='Append a new visit with fresh material and cite the earlier assessment. Keep its original result.'),
        'followUp':dict(required=['distinct question','linked scope','relevant evidence'],autoSelect=False),
        'metrics':['visits','memberChecks','eligibleLinks','citedFindings','unresolvedLeads','reviewFlags']
    }

    def adapt(k,prompt,usage):
        q=nodes[k]
        q['prompt']=q['proposition']=prompt
        q['metadata']['layerVersion']=VERSION
        q['metadata']['usage']=usage
        q['evidenceRequirements'].append(usage)

    adapt('inventory','Is the roster intact, and do we know the result for each member at this time?',
          'Use one assessment with a row per known member. Record member ID, time, answer, reason and direct evidence even for missing or stale samples. Do not repeat those rows as individual visits. Reassess a changed snapshot separately.')
    nodes['inventory']['assessmentCriteria']=dict(
        yes='The roster is complete, with a supported Yes or No for each member. Individual No results are allowed.',
        no='The roster demonstrably drops or duplicates a member or contains contradictory active dispositions for one member. Keep the actual member results.',
        unknown='The boundary or at least one result remains unresolved. Silence, a timeout or an old sample is not a negative result.')
    adapt('member','Does this individual meet the test during the specified interval?',
          'Use for a stand-alone check or a material exception. Prefer an inventory row for a routine group result.')
    adapt('operator','Does independent evidence identify the person who performed this exact operation?',
          'Name a person only with evidence linking that person to this operation. No requires positive evidence of unattended operation. Otherwise keep Unknown with the missing link and reopening condition.')
    adapt('coverage','Could the source capture and return this event throughout the stated scope and time?',
          'Use when a coverage question matters independently. A gap is often enough to explain why an event remains Unknown. Do not require reconciliation of an undisputed result.')
    adapt('reconciled','Does the combined evidence establish this event in the stated scope?',
          'Use to resolve competing accounts, shared origins or a material scope conflict. Do not repeat an already established answer.')
    adapt('sufficiency','Does this snapshot meet every stated evidence requirement?',
          'Ask only about a distinct evidentiary requirement. A missing member result is already visible in inventory.')
    adapt('custody','Did this physical item pass from the named party to the intended recipient in this handoff?',
          'A handoff and a later observation are different events. Follow the physical identifier across time. Record both uncertainty and contrary evidence.')

    prompt='Was this exact physical item used for the specified operation during this interval?'
    params={k:dict(type='URI',required=True,bindsTo='subject:'+k) for k in ['subject','assetId','systemId','operationId']}
    params['window']=dict(type='timeContext',required=True,bindsTo='timeContext')
    use=dict(id=PREFIX+'asset-use',prompt=prompt,proposition=prompt,parameters=params,
        applicabilityCriteria='Identify the physical item, observation system, operation and interval. A prior handoff may still be uncertain.',
        assessmentCriteria=dict(
            yes='A dated observation directly ties this operation to the item using its physical identifier or an unambiguous mapping valid at that time.',
            no='Authoritative complete evidence excludes this operation by this item, or a unique operation is reliably bound to a different physical item.',
            unknown='A label, booking, checkout, location, power state or presence alone cannot establish actual use. Keep the missing link and reopening evidence.'),
        evidenceRequirements=['Cite the observation, stable physical identifier and operation time. Resolve aliases as of that time. Use operator separately for a supported human attribution or proven unattended operation.'],
        metadata=dict(title='Check observed equipment use',displayId='asset-use',domain='Host',archetype='correlate',
            layerId='public',layerVersion=VERSION,source=dict(relationship='shared',references=[],scope='Physical operation only. File use and operator identity are separate questions.'),
            resultProfile='asset-use',assessmentEvidence='visit-bound'))
    nodes['asset-use']=use
    graph['questions'].append(use)
    graph['entryQuestionIds'].append(use['id'])
    def connect(s,t,answers,fields,why):
        assert set(fields)<=set(nodes[s]['parameters']) & set(nodes[t]['parameters'])
        for a in answers:
            graph['transitions'].append(dict(id=PREFIX+f'{s}-{a}-{t}',sourceQuestionId=PREFIX+s,
                targetQuestionId=PREFIX+t,guardOutcome=a,metadata=dict(introduced=VERSION,scopeRule='linked-scope',
                    leadBasis=why,retainBindings=fields)))
    connect('custody','asset-use',ALL,['assetId'],'Link the same physical item to a separately documented operation. Handoff uncertainty does not block independent evidence of use.')
    connect('asset-use','custody',ALL,['assetId'],'Test an independently evidenced transfer of this item. Use alone cannot prove a handoff.')
    connect('asset-use','operator',['yes'],['operationId','systemId'],'Check the operator of this confirmed operation on the same system. Retain its interval. Never substitute a borrower or account label.')
    connect('asset-use','coverage',['unknown'],[],'Follow only if an identified source offers a separate test of collection coverage.')
    return graph

if __name__=='__main__':
    graph=build()
    target=HOME/'shared/core.definition.json'
    raw=(json.dumps(graph,ensure_ascii=False,separators=(',',':'))+'\n').encode()
    if '--check' in sys.argv:
        if target.read_bytes()!=raw:raise SystemExit('Definition drift')
    else:target.write_bytes(raw)
    print(VERSION,sha256(raw).hexdigest(),len(graph['questions']),len(graph['transitions']))
