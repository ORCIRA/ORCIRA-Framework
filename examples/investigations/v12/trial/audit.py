"""Rebuild source ancestry from raw commands and check both stored readings.
No imports from the desk, its dependency tracker, graders or the candidate.
"""
import csv
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import sys

if not __debug__:
    raise RuntimeError("Checks require Python assertions")
source, out = map(Path, sys.argv[1:])
frozen = Path(__file__).resolve().parents[2]/'v11'/'trial'
study = json.loads((source/'study.json').read_bytes())
corrections, answers = [], []
totals = Counter()

def read(group, code):
    return json.loads((frozen/group/(code+'.json')).read_bytes())

def write(file, rows):
    with (out/file).open('w', newline='') as f:
        tab = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        tab.writeheader()
        tab.writerows(rows)

def order(lane):
    return sha256(json.dumps(['pair-11',lane],separators=(',',':')).encode()).digest()

def split(field):
    return set() if field=='-' else set(field.split(','))

def replay(case, arm, label):
    case_id = case['id']
    i = int(case_id[1:])
    panel = read('cases',case_id)
    mapped = read('reviews','R%02d'%i)[label]
    readings = {arm:mapped}
    if arm=='open':
        readings['second'] = read('sensitivity','M%d'%i)
    original = case[arm]
    lane = original['lane']
    phase = 0
    active, retired, redone = set(), set(), set()
    # Flatten each proof on insertion. A navigation parent never supplies evidence.
    trail, sources, direct, questions, verdict = {}, {}, {}, {}, {}
    pending = {}
    for action in read('records',lane):
        cmd,*p = action['command']
        if cmd=='ask':
            assert p[1] in panel['sources'] and p[1] not in active
            active.add(p[1])
        elif cmd=='find':
            q,a,refs,uses,origin,claim,basis,*gap = p
            k = len(trail)+1
            deps = set(map(int,split(uses)))
            assert deps <= trail.keys()-retired and split(refs) <= active
            assert claim.strip() and basis.strip() and (a!='u' or gap[0].strip())
            if origin.startswith('r'):
                prior = int(origin[1:])
                assert prior not in redone and questions[prior]==q
                redone.add(prior)
                retired.update(j for j,path in trail.items() if prior in path)
                if prior in pending:
                    hit = pending.pop(prior)
                    hit.update(new=k, after=a, unchanged=a==verdict[prior])
            else:
                assert origin=='0' or int(origin) in trail.keys()-retired
            trail[k] = {k}.union(*(trail[d] for d in deps))
            direct[k],questions[k],verdict[k] = split(refs),q,a
            sources[k] = direct[k].union(*(sources[d] for d in deps))
            assert sources[k] and not (trail[k]&retired) and sources[k]<=active
            saved = original['steps'][k-1]
            assert (saved['q'],saved['a'],saved['claim'],saved['basis'])==(q,a,claim,basis)
            assert set(saved['refs'])==direct[k] and set(saved['uses'])==deps
            totals[arm+'_visits'] += 1
        elif cmd=='report':
            ids = list(map(int,p))
            frame = original['reports'][phase]
            assert ids==frame['ids'] and frame['end']==len(trail)
            assert sorted(retired)==frame['stale'] and sorted(active)==frame['active']
            paths = set().union(*(trail[k] for k in ids))
            assert not (paths&retired) and all(sources[k]<=active for k in paths)
            assert not pending, (case_id,arm,phase,pending)
            for reader,review in readings.items():
                entries = review['reports'][phase]
                assert len(entries)==len(panel['key'][phase])==5
                for j,(item,key) in enumerate(zip(entries,panel['key'][phase])):
                    expected,*needed = key
                    v = int(item[1:]) if item!='-' else 0
                    assert not v or v in paths
                    explicit = bool(v and item[0].islower())
                    correct = item[0].lower()==expected
                    proof = sources.get(v,set())
                    missing = set(needed)-proof
                    if reader==arm:
                        score = frame['scores'][j]
                        assert score['visit']==v and score['refs']==sorted(proof)
                        assert score['trail']==sorted(trail.get(v,set()))
                        assert score['strict']==(explicit and correct) and score['missing']==sorted(missing)
                    answers.append(dict(case=case_id,reader=reader,phase=phase,objective=j+1,
                        visit=v,expected=expected,reading=item[0].lower(),correct=correct,direct=explicit,
                        strict=explicit and correct,cited=explicit and correct and not missing,
                        missing=' '.join(sorted(missing)),opening=review['opening'][j]>0))
            if phase<2:
                change = panel['corrections'][phase]
                dropped = set(change['withdraws'])
                affected = {k for k in trail.keys()-retired if sources[k]&dropped}
                immediate = {k for k in affected if direct[k]&dropped}
                effect = original['effects'][phase]
                assert sorted(affected)==effect['affected'] and sorted(immediate)==effect['direct']
                assert sorted(affected-immediate)==effect['indirect']
                totals['withdrawals'] += 1
                for k in sorted(affected):
                    pending[k] = dict(case=case_id,arm=arm,phase=phase+1,source=change['id'],
                        old=k,test=questions[k],before=verdict[k],direct=k in immediate)
                    corrections.append(pending[k])
                retired.update(affected)
                active.difference_update(dropped)
                active.add(change['id'])
            phase += 1
        else:
            assert cmd in ('plan','status'),cmd
    assert phase==3 and len(trail)==len(original['steps'])

for case in study['cases']:
    pair = sorted(('open','guided'),key=lambda a:order(case[a]['lane']))
    for arm,label in zip(pair,'AB'):
        replay(case,arm,label)

write('rechecks.csv',corrections)
write('findings.csv',answers)
results = {}
for reader in ['open','guided','second']:
    rows = [r for r in answers if r['reader']==reader]
    assert len(rows)==180
    stats = {k:sum(r[k] for r in rows) for k in ('correct','direct','strict','cited')}
    stats.update(opening=sum(r['opening'] for r in rows if not r['phase']),answers=len(rows),
        completeReports=sum(all(r['cited'] for r in rows if r['case']==c['id'] and r['phase']==p)
                            for c in study['cases'] for p in range(3)),
        completeCases=sum(all(r['cited'] for r in rows if r['case']==c['id']) for c in study['cases']))
    results[reader] = stats
    if reader!='second':
        base = study['summary'][reader]
        assert stats['cited']==base['direct_supported'] and stats['strict']==base['strict']
        assert stats['opening']==base['opening']['direct']
first,second = ([r for r in answers if r['reader']==reader] for reader in ['open','second'])
agreement = Counter((x['direct'],y['direct']) for x,y in zip(first,second))
n=len(first)
observed = sum(v for (a,b),v in agreement.items() if a==b)/n
expected = sum((sum(r['direct']==a for r in first)/n)*(sum(r['direct']==a for r in second)/n) for a in (True,False))
results['agreement'] = dict(n=n,both=agreement[True,True],neither=agreement[False,False],
    firstOnly=agreement[True,False],secondOnly=agreement[False,True],kappa=(observed-expected)/(1-expected))
assert len(corrections)==264 and all('new' in v for v in corrections)
results['reconstruction'] = dict(totals,hits=len(corrections),direct=sum(v['direct'] for v in corrections),
    indirect=sum(not v['direct'] for v in corrections),unchanged=sum(v['unchanged'] for v in corrections),
    indirectUnchanged=sum(v['unchanged'] and not v['direct'] for v in corrections))
# Resample whole paired simulations. These intervals only describe sensitivity to this panel.
with (out/'choices.csv').open() as f:
    choices = list(csv.DictReader(f))
clusters = []
for case in study['cases']:
    margins = [int(int(r['after'])<=3)-int(int(r['before'])<=3) for r in choices if r['case']==case['id']]
    clusters.append((sum(margins),len(margins),margins.count(1),margins.count(-1)))
rng = random.Random(120031)
estimates = []
for _ in range(10000):
    sample = rng.choices(clusters,k=len(clusters))
    opportunities = sum(s[1] for s in sample)
    if opportunities:
        estimates.append(sum(s[0] for s in sample)/opportunities)
estimates.sort()
results['withinThree'] = dict(n=len(choices),gained=sum(s[2] for s in clusters),lost=sum(s[3] for s in clusters),
    positiveCases=sum(s[0]>0 for s in clusters),negativeCases=sum(s[0]<0 for s in clusters),
    resamples=len(estimates),lower=estimates[int(len(estimates)*.025)],upper=estimates[int(len(estimates)*.975)])
(out/'audit.json').write_text(json.dumps(results,indent=2)+'\n')
print(results)
