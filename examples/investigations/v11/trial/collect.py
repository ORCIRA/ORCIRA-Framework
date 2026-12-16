"""Capture originals exactly once, then replay and compare masked review packets."""
from hashlib import sha256
from pathlib import Path
import json
import sys

from blind import read, validate, packet, prepare, HERE, LANES, PAIRS, require


def verify(name):
    for row in (HERE/name).read_text().splitlines():
        expected, rel = row.split('  ',1)
        require(sha256((HERE/rel).read_bytes()).hexdigest()==expected, 'File changed '+rel)


def seal(name,files):
    with (HERE/name).open('x') as f:
        for p in sorted(files):
            f.write(sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(HERE).as_posix()+'\n')


def copy_new(p,q):
    with q.open('xb') as f:
        f.write(p.read_bytes())


def collect(root):
    logs=root/'field/logs'
    verify('inputs.sha256')
    for lane in LANES:
        read(lane,logs)
    for lane in LANES:
        copy_new(logs/f'{lane}.json',HERE/'records'/f'{lane}.json')
    seal('records.sha256',[HERE/'reader.txt',HERE/'blind.py',*(HERE/'records').glob('*.json')])
    prepare(root/'check')
    (root/'field/close').touch()


def collect_reviews(root):
    verify('records.sha256')
    for i in PAIRS:
        path=root/'check'/f'R{i:02}'
        require((path/'reader.txt').read_bytes()==(HERE/'reader.txt').read_bytes(),'Instructions changed')
        require(json.loads((path/'packet.json').read_bytes())==packet(i),'Changed packet')
        validate(i,json.loads((path/'review.json').read_bytes()))
    for i in PAIRS:
        copy_new(root/'check'/f'R{i:02}/review.json',HERE/'reviews'/f'R{i:02}.json')
    seal('reviews.sha256',(HERE/'reviews').glob('*.json'))


if __name__=='__main__':
    {'collect':collect,'reviews':collect_reviews}[sys.argv[1]](Path(sys.argv[2]))
