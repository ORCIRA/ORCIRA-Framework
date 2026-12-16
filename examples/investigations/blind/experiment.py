"""Replay frozen reader submissions. No model calls, policy actions or network."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from reader_adapter import here, load, previous, replay, root, save
from check_graph import regression
from findings import review
from followup import verify_alternatives
from revision import encoded, reviewed_bytes, final_bytes

trial = here / 'trial'
candidate = here / 'shared/blind.definition.json'
retested = here / 'shared/retest.definition.json'
latest = here / 'shared/core.definition.json'
groups = {
    'before': ('packets', 'red blue green yellow', previous),
    'repeat': ('packets', 'east west', candidate),
    'unseen': ('cyber', 'alpha beta', candidate),
    'retest': ('retest', 'iris jade', retested),
    'confirmation': ('confirmation', 'maple pine', latest),
    'transfer': ('holdout', 'north south', candidate),
}


def verify_seals():
    assert candidate.read_bytes() == encoded()
    assert retested.read_bytes() == reviewed_bytes()
    assert latest.read_bytes() == final_bytes()
    for name in ('sealed', 'holdout-seal', 'cyber-seal', 'retest-seal', 'confirmation-seal', 'results-seal'):
        for line in (trial / (name + '.txt')).read_text().splitlines():
            digest, filename = line.split()
            path = {'v4.json': previous, 'revision.json': candidate, 'graph.json': retested, 'incidents.json': trial/'retest.json',
                    'shared/core.definition.json':latest, 'trial/confirmation.json':trial/'confirmation.json'}.get(filename, trial / filename)
            assert sha256(path.read_bytes()).hexdigest() == digest, filename


def answer_key(dataset):
    if dataset == 'confirmation':
        _, subset = answer_key('retest')
        assert load(trial/'confirmation.json') == [p for p in load(trial/'retest.json') if p['id'] in 'CL']
        expected = {k:subset[k] for k in 'CL'}
        return expected, expected
    if dataset == 'retest':
        _, original = answer_key('packets')
        _, unseen = answer_key('cyber')
        expected = {k:v for k,v in (original | unseen).items() if k in 'BCDJL'}
        assert load(trial/'retest.json') == [p for file in ('packets','cyber')
            for p in load(trial/(file+'.json')) if p['id'] in expected]
        return expected, expected
    if dataset != 'packets':
        sealed = load(trial / (dataset + '-key.json'))
        return sealed, sealed
    sealed = load(trial / 'standard.json')

    def labels(name):
        return {r['id']: [c['answer'] for c in r['claims']] for r in load(trial / name)}

    adjudicated = labels('language.json')
    assert labels('plain.json') == adjudicated
    diff = {k + str(n): (a,b) for k in sealed
            for n,(a,b) in enumerate(zip(sealed[k], adjudicated[k], strict=True),1) if a != b}
    assert diff == {k: ('unknown','no') for k in ('C5','D4','F5')}
    return sealed, adjudicated


def score(dest, name, dataset, readers, definition):
    packets = {p['id']:p for p in load(trial / (dataset + '.json'))}
    submissions = {r:load(trial / (r + '.json')) for r in readers.split()}
    sealed, key = answer_key(dataset)
    questions = {q['metadata']['displayId']:q for q in load(definition)['questions']}
    assert packets.keys() == key.keys() == sealed.keys()
    result = replay(dest / name, definition, packets, submissions)
    assert result['pin']['sha256'] == sha256(definition.read_bytes()).hexdigest()
    assert all(s['routing'] == s['handoff'] == 'pass' and not s['issues']
               for s in result['strict'].values()), result['strict']
    concerns = load(trial/'path-review.json')
    by_case = {k:[] for k in packets}
    rows = []
    for reader, cases in submissions.items():
        assert len({c['id'] for c in cases}) == len(cases)
        for case in cases:
            k = case['id']
            assert case['steps'][-1]['q'] == 'handoff'
            assert sum(s['q'] == 'handoff' for s in case['steps']) == 1
            by_case[k].append([c['answer'] for c in case['claims']])
            for i, c in enumerate(case['claims']):
                step = case['steps'][c['step']-1] if c['step'] else None
                assert step or c.get('gap')
                assert not step or step['q'] != 'handoff'
                correct = c['answer'] == key[k][i]
                matches = bool(correct and step and step['answer'] == c['answer'])
                note = review(questions[step['q']] if step else None,matches,
                              concerns.get(reader+'-'+k+str(i+1),concerns.get(reader+'-'+k,'')))
                rows.append(dict(round=name,reader=reader,claim=k+str(i+1),
                    text=packets[k]['claims'][i],sealed=sealed[k][i],expected=key[k][i],
                    answer=c['answer'],refs=' '.join(c['refs']),reason=c['why'],step=c['step'],
                    question=step['q'] if step else '',recorded=step['answer'] if step else '',
                    gap=c.get('gap',''),correct=correct,linked=matches,review=note))
    assert all(len(pair)==2 for pair in by_case.values())
    agreement = sum(a==b for x,y in by_case.values() for a,b in zip(x,y,strict=True))
    summary = dict(version=result['pin']['version'],histories=result['validated'],visits=result['steps'],
        claims=len(rows),sealed=sum(c['answer']==c['sealed'] for c in rows),
        correct=sum(c['correct'] for c in rows),linked=sum(c['linked'] for c in rows),
        reviewed=None if name=='transfer' else sum(not c['review'] for c in rows),
        unlinked=sum(not c['step'] for c in rows),agreement=agreement,
        both=sum(all(c['linked'] for c in rows if c['claim']==k+str(n)) for k in packets for n in range(1,6)))
    return summary, rows


def experiment(dest):
    verify_seals()
    catalog = regression(dest)
    verify_alternatives(dest,latest)
    stats = {}
    rows = []
    for name, spec in groups.items():
        stats[name], items = score(dest,name,*spec)
        rows.extend(items)
        print(name,stats[name],flush=True)
    # Confirm the same choices also serialize against the latest pin. No new answers.
    packets = {p['id']:p for f in ('packets','cyber') for p in load(trial/(f+'.json'))}
    submissions = {r:load(trial/(r+'.json')) for r in ('east','west','alpha','beta')}
    port = replay(dest/'same-core',latest,packets,submissions)
    assert port['pin'] == catalog['core']
    assert port['validated'] == 18
    assert all(s['routing'] == s['handoff'] == 'pass' and not s['issues'] for s in port['strict'].values())
    summary = dict(original=catalog['stats'],readers=stats,latest=catalog['core'],
                   reusedHistories=port['validated'])
    save(dest/'results.json',summary)
    with (dest/'claims.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    assert load(here/'results.json') == summary, 'Review results have changed'
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path)
    args = parser.parse_args()
    if not __debug__ or Path.cwd()!=root:
        raise SystemExit('Run with assertions enabled from the framework root')
    if args.out and (args.out.resolve().is_relative_to(root) or root.is_relative_to(args.out.resolve())):
        raise SystemExit('Choose a dedicated folder outside the checkout')
    with TemporaryDirectory() as tmp:
        experiment(args.out or Path(tmp))
