"""Author the successor without reading a case, a response plan or an expected answer."""
import json
from hashlib import sha256
from pathlib import Path
from templates import expand, encoded, PARENT, PIN

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
VERSION = '4.0.0-draft.5'
HANDOFF = 'urn:orcira:core:handoff'
OWN = 'own-bound-assessment-evidence'


def definition():
    raw = PARENT.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError('Unexpected draft.4 definition')
    graph = expand(json.loads(raw))
    if encoded(graph) != raw:
        raise ValueError('Question meaning or binding drift requires a separate version review')
    meta = graph['metadata']
    meta['derivedFrom'] = dict(version=graph['version'], sha256=PIN)
    graph['version'] = meta['layers'][0]['version'] = VERSION
    meta['entryModes'].update(
        resume='Cite earlier matching assessments for the same domain, complete subjects and interval.',
        case='After all selected leads are assessed, open handoff once and index the whole investigation.')
    meta['assessmentEvidence'] = {
        'visit-bound': 'Supply a direct observation with method, evidence references, the visit ID in '
                       'metadata.examinedFor and the bound time context. A repeat requires new material.'}
    meta['composition'] += (
        ' A first assessment may present its own evidence. Proofs of prior matching and validation remain separate.'
        ' A case may request handoff independently of its last branch. Preserve every current assessment,'
        ' unresolved lead and revision review. Handoff is not incident closure.')
    graph['entryQuestionIds'].append(HANDOFF)
    for q in graph['questions']:
        m = q['metadata']
        if OWN in m.get('resumePrerequisites', []):
            m['resumePrerequisites'].remove(OWN)
            m['assessmentEvidence'] = 'visit-bound'
        if q['id'] == HANDOFF:
            m['resumePrerequisites'] = ['case-inventory']
    return graph


if __name__ == '__main__':
    shared = HERE/'shared'
    shared.mkdir(exist_ok=True)
    (shared/'core.definition.json').write_bytes(encoded(definition()))
