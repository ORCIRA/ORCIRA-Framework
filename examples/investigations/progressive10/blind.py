"""Render only the record an independent reader may see. Omit both submissions."""
import json
import sys
from pathlib import Path

from broker import ASSIGNMENTS, verify
from engine import D, Q, check, load, rerun, sha

READERS = {f'R{i}': k for i, k in enumerate(sorted(ASSIGNMENTS, key=lambda x: sha(['transfer', x])), 1)}
STAGES = ('before', 'after')


def observation(lane, base=D/'records'):
    index, arm = ASSIGNMENTS[lane]
    case = load(index)
    verify(case)
    desk = rerun(case, arm, json.loads((base/f'{lane}.json').read_bytes()))
    check(desk.stage == 'done', 'Unsealed record')
    return desk


def packet(desk):
    data = {'alert': desk.case['alert'], 'claims': desk.case['claims']}
    for phase in STAGES:
        rows = [s for s in desk.steps if s['stage'] == phase]
        exhibits = (['U'] if phase == 'after' else []) + [s['source'] for s in rows if s['source'] != '-']
        data[phase] = {'exhibits': {k: desk.exhibits[k] for k in exhibits}, 'visits': rows}
    data['criteria'] = {k: {field: Q[k][field] for field in
                          ('prompt', 'assessmentCriteria', 'applicabilityCriteria', 'evidenceRequirements')}
                        for k in sorted({s['q'] for s in desk.steps} - {'GAP'})}
    return data


def materialize_reviews(root):
    for reader, lane in READERS.items():
        path = root/reader
        path.mkdir(parents=True, exist_ok=False)
        (path/'assignment.json').write_text(json.dumps(packet(observation(lane)), ensure_ascii=False, indent=1)+'\n')
        (path/'instructions.txt').write_bytes((D/'review.txt').read_bytes())


if __name__ == '__main__':
    materialize_reviews(Path(sys.argv[1]))
