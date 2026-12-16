"""Capture a complete trial with no partial records."""
from pathlib import Path
from hashlib import sha256
from blind import D, READERS, ASSIGNMENTS, observation, materialize_reviews
import sys


def seal(name, files):
    with (D/name).open('x') as out:
        for p in sorted(files):
            out.write(f'{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(D)}\n')


def collect(path):
    logs = path/'field/logs'
    for lane in ASSIGNMENTS:
        observation(lane, logs)
    for lane in ASSIGNMENTS:
        name = lane+'.json'
        with (D/'records'/name).open('xb') as f:
            f.write((logs/name).read_bytes())
    seal('readings.sha256', [D/'blind.py', D/'review.txt', *(D/'records').glob('*.json')])
    materialize_reviews(path/'check')
    (path/'field/close').touch()


if __name__ == '__main__':
    collect(Path(sys.argv[1]))
