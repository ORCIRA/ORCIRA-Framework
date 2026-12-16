"""Prepare objective mapping packets. The authored keys and condition labels stay withheld."""
import sys
import json
from pathlib import Path
from broker import LANES
from engine import case, replay, Q, HERE, digest, require

PAIRS={i:dict(zip('AB',sorted([k for k,(n,arm) in LANES.items() if n==i],
                               key=lambda k:digest(['pair-11',k])))) for i in range(1,13)}


def read(lane,folder=HERE/'records'):
    i,arm=LANES[lane]
    return replay(case(i),arm,json.loads((folder/f'{lane}.json').read_bytes()))


def packet(i):
    c=case(i)
    result=dict(alert=c['alert'],objectives=c['claims'],traces={})
    used=set()
    for label,lane in PAIRS[i].items():
        d=read(lane)
        used.update(s['q'] for s in d.ledger.steps)
        result['traces'][label]=dict(opening={str(j):v for j,v in enumerate(d.plan,1)},
            reports=[p['ids'] for p in d.reports],visits=d.ledger.steps)
    result['criteria']={k:dict(prompt=Q[k]['prompt'],test=Q[k]['assessmentCriteria']) for k in sorted(used-{'GAP'})}
    return result


def prepare(root):
    for i in PAIRS:
        target=root/f'R{i:02}'
        target.mkdir(exist_ok=False,parents=True)
        (target/'packet.json').write_text(json.dumps(packet(i),ensure_ascii=False,indent=1)+'\n')
        (target/'reader.txt').write_bytes((HERE/'reader.txt').read_bytes())


def validate(i,review):
    require(set(review)=={'A','B'},'Expected two traces')
    for label,lane in PAIRS[i].items():
        d=read(lane)
        r=review[label]
        require(set(r)=={'opening','reports','flags','extra','note'},'Review shape')
        require(len(r['opening'])==5 and all(type(x) is int and abs(x)<=len(d.plan) for x in r['opening']),'Plan IDs')
        require(len(r['reports'])==3,'Report count')
        for phase,answers in enumerate(r['reports']):
            require(len(answers)==5,'Objective count')
            for v in answers:
                require(v=='-' or (v[0] in 'YNUynu' and int(v[1:]) in d.reports[phase]['ids']),f'{lane} bad reference {v} in phase {phase}')
        require(len(set(f['visit'] for f in r['flags']))==len(r['flags']),'Duplicate flag')
        require(all(1<=f['visit']<=len(d.ledger.steps) and f['why'].strip() for f in r['flags']),'Invalid flag')
        require(isinstance(r['extra'],list) and isinstance(r['note'],str),'Extra or note')


if __name__=='__main__':
    prepare(Path(sys.argv[1]))
