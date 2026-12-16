"""Patch the pinned draft.8 candidate. Historical definitions remain byte-identical."""
from hashlib import sha256
from pathlib import Path
import json,sys
HOME=Path(__file__).resolve().parent
PIN='bee18e1a2a1590d43b25398ca52758b4f48e45a7c62606376b721a13010caf49'
VERSION='4.0.0-draft.8.1'
PREFIX='urn:orcira:core:'
SOURCES=['Q155','Q150','Q153','Q83','commit']

def build():
    parent=(HOME.parent/'v8/shared/core.definition.json').read_bytes()
    if sha256(parent).hexdigest()!=PIN: raise ValueError('Unexpected draft.8 parent')
    graph=json.loads(parent)
    m=graph['metadata']
    m['derivedFrom']=dict(version=graph['version'],sha256=PIN)
    graph['version']=m['layers'][0]['version']=VERSION
    policy=m['reviewPolicy']
    checks=[
      ('scope','Scope and time','State each material conclusion separately. Preserve exact object, version, action, location, time and units. Separate an observation at one instant from a conclusion across a period.'),
      ('coverage','Group coverage','For each bounded group and window, say who belongs and whether each member appears exactly once. Report counts and explicitly state whether everyone has a current result. Incomplete coverage can be certain when an individual result is unknown. State material individual outcomes separately.'),
      ('events','Distinct events','Separate the original action, copies, retries and status changes. Identify which records describe the same event, what actually completed, and what remains uncertain.'),
      ('attribution','Who acted','Separate assignment, possession, use and operator. State both who acted and which plausible alternatives the evidence rules out, when supported. If only a shared identity is established, leave the person unknown.'),
      ('evidence','Evidence and gaps','Check each finding against its direct exhibits and contrary evidence. Cite only supplied sources. Keep unresolved conclusions explicit and state what is missing and what would reopen each lead.')]
    policy['handoff']=dict(
      instructions='Before handing off each case, apply all five checks below. Use separate findings from existing steps to state missing conclusions. Do not add a visit just to report a result. Include a handoff object on the case with each check ID mapped to an array of relevant one-based finding numbers. Use [] only if the check does not apply. Scope and evidence always apply. Cover every finding in evidence. These references do not replace explicit findings.',
      checks=[dict(id=k,title=t,prompt=p) for k,t,p in checks],
      required=['scope','evidence'],requiredQuestions={'inventory':'coverage','operator':'attribution','asset-use':'attribution','custody':'attribution'},
      referenceUnit='finding',invalidateOnChange=True)
    policy['directions']+=['For an observed digital action with a validated record, go directly to operator for the same action, system and interval. A session is unnecessary. The lead is separate from proof of who acted.',
      'Before submission follow reviewPolicy.handoff. Report each material exclusion and uncertainty, even when the investigative visit is already complete.']
    qs={q['id'].split(':')[-1]:q for q in graph['questions']}
    for k in SOURCES:
        reason=('The validated identity action' if k in ('Q155','Q150') else 'The confirmed operation')+' can be checked for individual attribution without a session. Use only for the same observed operation, system and time window. The source identifies the action, never its human operator by itself.'
        retain=['operationId'] if 'operationId' in qs[k]['parameters'] else []
        graph['transitions'].append(dict(id=PREFIX+k+'-yes-operator',sourceQuestionId=PREFIX+k,
          targetQuestionId=PREFIX+'operator',guardOutcome='yes',
          metadata=dict(introduced=VERSION,scopeRule='linked-scope',leadBasis=reason,retainBindings=retain,digitalAttribution=True)))
    for k in SOURCES+['operator','inventory']:
        q=qs[k]
        extra=('Record coverage separately from member states, including the denominator, missing results and roster defects.' if k=='inventory' else
          'Use distinct records to identify a human. A shared login or duty roster alone leaves the person Unknown. Do not assume a session or require a session record.' if k=='operator' else
          'If this answer is Yes and the record identifies an observed digital operation, operator can test human attribution without a session. Retain the evidenced action, system and time. Never invent a missing identifier.')
        q['metadata']['layerVersion']=VERSION
        q['metadata']['usage']=(q['metadata'].get('usage','')+' '+extra).strip()
        q['evidenceRequirements'].append(extra)
    return graph

if __name__=='__main__':
    raw=(json.dumps(build(),ensure_ascii=False,separators=(',',':'))+'\n').encode()
    dest=HOME/'shared/core.definition.json'
    if '--check' in sys.argv:
        if dest.read_bytes()!=raw: raise SystemExit('Definition drift')
    else: dest.write_bytes(raw)
    print(VERSION,sha256(raw).hexdigest())
