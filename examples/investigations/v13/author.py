"""Build draft.13 from draft.11 without changing a single investigative test or guard."""
import sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v10'))
from catalog import factor,compile_graph
PARENT='8bfef45a2e0e7ac218dc01e9377925aa5d46a197c8f1d9b94690c9ebe0146003'
VERSION='4.0.0-draft.13'
# Fixed vocabulary. Prompts below describe potentially useful questions, never conclusions.
RULES=[
('attachment attachments attached enclosure','part artifact-risk use','Which copy arrived, what could it do, and was that copy actually opened or used? Check each separately.'),
('email mail mailbox inbox message messages','Q5 part interaction','Which mailbox received which message revision? Check attachments and human interaction only where relevant.'),
('forward forwarded forwarding','mail-rule rule-match received','Was a rule active, did it apply to this message, and what reached the destination?'),
('session sessions login sign-in signins logon','session-action controller','Which action belongs to which session? What independently identifies its controller?'),
('account accounts identity user username owner operator actor badge','assignment operator','Who held this identifier and who actually performed the action? Separate those findings.'),
('permission permissions approval approved authorized authorised authority grant allowed access','approval effective grant-used','What was allowed, what was in force, and which permission was actually used?'),
('process execution executed executable ran running launched','Q2 use behavior','What ran, on which system, using which version? What effect is actually documented?'),
('file files document documents artifact copy copies version revision','bytes use','Which exact file or revision is involved, and what happened to that copy?'),
('transfer transferred sent delivered received arrival reached destination exported export download uploaded','payload received','What left the source, and which exact content reached which destination?'),
('field fields value values populated blank empty redacted','field-present difference','Which fields held values on the relevant revision? Check for differences between versions.'),
('visible visibility displayed display displays screen view viewed shown showed shows appears appeared preview panel monitor','display','What could actually be seen in each specific view? Separate the display from any action or person it suggests.'),
('clicked opened followed link links request requested','interaction submitted','What initiated the interaction? Separate a request, a person acting, and any accepted submission.'),
('change changed changes modified updated reversed restored enabled disabled removed added deleted','commit history','Which state was in effect before and after the event? Check the actual change, including any reversal.'),
('status stage queued accepted complete completed release released pending submitted confirmed confirmation','stage reconciled','How far did the operation actually progress? Test each reported stage separately.'),
('same match matches matching duplicate duplicates different identical repeated repeat again both linked related associated','same-entity relation','Which observations refer to the same underlying item or event? What independent evidence connects them?'),
('before after earlier later first last during while between until time timestamp simultaneous order','order','Which events fall in the stated window, and which orderings can the available clocks establish?'),
('count counts number distinct unique separate times twice once multiple duplicate duplicates','distinct entity-count','How many distinct events or entities are documented after resolving repeated observations?'),
('group groups population roster member members list inventory every each everyone all cohort','inventory all-members','Who or what belongs in scope? Can the condition be established for each qualifying member?'),
('total sum size volume amount units quantity bytes amounts combined','quantity','What is the total in the stated units for this population and cutoff?'),
('above exceeds exceed higher lower greater fewer compared comparison than larger smaller','exceeds comparison','Which measurements are comparable in units, scope and time? Does the claimed comparison hold?'),
('service outage availability impact disruption degraded recovery recovered baseline','service-effect recovery','What changed against the baseline and was any recovery sustained?'),
('handed handoff custody physical returned collected pickup picked possession','custody asset-use','Who received the exact item? What separately establishes its use?'),
('missing absent unknown unavailable incomplete gap gaps stopped silent lost','coverage','Could the available source detect this event throughout the interval? What remains unknown?'),
('conflict conflicting inconsistent discrepancy disputed contradicts versus instead yet however','relation reconciled','Which accounts are independently sourced? What would resolve the contradiction?')
]

def generate(check=True):
    raw=(HERE.parent/'v11/shared/core.definition.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PARENT:raise ValueError('wrong parent')
    g=json.loads(raw)
    metadata=g['metadata']
    metadata['derivedFrom']=dict(version=g['version'],sha256=PARENT)
    metadata['layers'][0]['version']=g['version']=VERSION
    ids={q['id'].split(':')[-1]:q['id'] for q in g['questions']}
    metadata['openingQuestions']=dict(version=1,limit=4,input='alert',automatic=False,
        policy='Optional planning questions only. Every finding requires its own evidence and scope.',
        rules=[dict(words=w.split(),tests=[ids[k] for k in q.split()],prompt=p) for w,q,p in RULES])
    catalog=factor(g)
    if compile_graph(catalog)!=g:raise ValueError('round trip')
    folder=HERE/'shared';folder.mkdir(exist_ok=True)
    for k,d in [('catalog',catalog),('definition',g)]:
        raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
        target=folder/f'core.{k}.json'
        if check:
            if target.read_bytes()!=raw:raise ValueError(k+' changed')
        else:target.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()
if __name__=='__main__':print(generate('--write' not in sys.argv))
