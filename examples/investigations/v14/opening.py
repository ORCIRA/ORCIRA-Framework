"""The checklist is retrieved from the same pinned graph as the evidence receiver."""
from pathlib import Path
import json,hashlib
DIGEST='2392cc662d989486ac0916a40bf40ee7d3a51e16af8b762a8cc66c8113879820'
raw=Path(__file__).with_name('shared').joinpath('core.definition.json').read_bytes()
if hashlib.sha256(raw).hexdigest()!=DIGEST:raise ValueError('draft.14 drift')
policy=json.loads(raw)['metadata']['claimChecklist']

def render(stage):
    if stage not in ('beforeEvidence','withEvidence'):raise ValueError('unknown stage')
    return 'Claim checklist\n'+'\n'.join(f'{i}. {q}' for i,q in enumerate(policy[stage],1))
