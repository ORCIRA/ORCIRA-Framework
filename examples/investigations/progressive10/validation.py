"""Check immutable trial inputs, replay collected observations and validate reader reports."""
import json
from hashlib import sha256

from blind import STAGES, READERS, D, observation, check, packet
from collect import seal


def manifest(name):
    for line in (D/name).read_text().splitlines():
        digest, rel = line.split('  ', 1)
        check(sha256((D/rel).read_bytes()).hexdigest() == digest, f'Manifest mismatch in {rel}')


def validate(desk, review):
    check(set(review) == {*STAGES, 'invalidSteps', 'issues'}, 'Review shape')
    for phase in STAGES:
        visible = {s['id'] for s in desk.steps if s['stage'] == 'before' or phase == 'after'}
        check(len(review[phase]) == 5, 'Claim count')
        for item in review[phase]:
            check(set(item) == {'via','a','note','grade'} and item['a'] in ('y','n','u','?'), 'Invalid reconstruction')
            check(item['grade'] in ('direct','partial','absent','wrong') and item['note'].strip(), 'Missing explanation')
            check(set(item['via']) <= visible and (item['via'] or item['a']=='?'), 'Missing or future provenance')
    for issue in review['invalidSteps']:
        check(issue['id'] in visible and issue['why'].strip(), 'Invalid visit citation')
    check(all(isinstance(t,str) for t in review['issues']), 'Invalid issue')


def capture(root):
    for key, lane in READERS.items():
        desk = observation(lane)
        path = root/key
        check(packet(desk) == json.loads((path/'assignment.json').read_bytes()), 'Packet changed')
        check((path/'instructions.txt').read_bytes()==(D/'review.txt').read_bytes(), 'Instructions changed')
        validate(desk, json.loads((path/'review.json').read_bytes()))
    for key in READERS:
        with (D/'reviews'/f'{key}.json').open('xb') as f:
            f.write((root/key/'review.json').read_bytes())
    seal('reviews.sha256', (D/'reviews').glob('*.json'))


def readings():
    for name in ('inputs.sha256', 'readings.sha256', 'reviews.sha256'):
        manifest(name)
    for key, lane in READERS.items():
        desk = observation(lane)
        review = json.loads((D/'reviews'/f'{key}.json').read_bytes())
        validate(desk, review)
        yield lane, key, desk, review
