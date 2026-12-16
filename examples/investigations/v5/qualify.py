"""Offline, fail-closed qualification of the draft and the two fixed replay sets."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from report import render
from definition import HERE, ROOT, definition, encoded
from level2.replay import GRAPH, RANKING, FIXTURES, read, replay, write

sys.path.insert(0, str(HERE.parent/'v4'))
from build import compile_all, exports


def run(*cmd):
    subprocess.run(cmd, cwd=ROOT, check=True)


def capture(path,*cmd):
    result = json.loads(subprocess.check_output(cmd,cwd=ROOT))
    write(path,result)
    return result


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def overview(out):
    math = read(out/'math/summary.json')
    pin = digest(GRAPH)
    orig = read(out/'original-twenty/records/catalog.json')
    probes = read(out/'probes.json')
    second = read(out/'level2/summary.json')
    checks = read(out/'original-twenty/checks.json')
    extra = read(out/'extra.json')
    aliases = read(out/'aliases.json')
    assert all(item['sha256']==pin for item in [math,orig['core'],probes,second,checks,extra['pin'],aliases])
    assert len(checks['results'])==20 and len(extra['results'])==2
    assert probes['negative']['guardMismatch']==2*len(read(GRAPH)['transitions'])
    assert len(read(out/'handoff.json'))==9
    return dict(version=math['version'],sha256=pin,rankingSha256=digest(RANKING),
        casesSha256=digest(FIXTURES),templatesSha256=digest(HERE/'templates.json'),
        topology={k:math[k] for k in ['totals','entries','fresh','resumes','firstVisits','visitBound','pairs',
                                      'isolates','weak','components','largestSingleFresh','singleRootMaxScopedUpper']},
        structuralTests=probes,additionalExamples=extra['validated'],original=orig['stats'],level2=second)


def qualify(out):
    if ROOT in [out,*out.parents] or out.exists() and any(out.iterdir()):
        raise SystemExit('Choose an empty output directory outside the checkout')
    out.mkdir(parents=True,exist_ok=True)
    python = [sys.executable,'-B']
    graph = definition()
    assert encoded(graph)==GRAPH.read_bytes(), 'Rebuilt definition differs from the reviewed bytes'
    for test in ['test_templates.py','test_aliases.py']:
        run(*python,HERE/test)
    capture(out/'aliases.json',*python,HERE/'aliases.py',GRAPH)
    original = out/'original-twenty'
    records = exports(original,*compile_all(original,graph))
    assert (records/'core.definition.json').read_bytes()==GRAPH.read_bytes()
    capture(original/'checks.json','node',HERE/'validate.mjs',GRAPH,records,'original')
    run(*python,HERE/'math_audit.py',GRAPH,records,out/'math')
    run(*python,HERE/'math_audit_test.py',GRAPH,records)
    capture(out/'handoff.json','node',HERE/'handoff.test.mjs')
    capture(out/'probes.json','node',HERE/'probes.mjs',GRAPH)
    capture(out/'extra.json','node',HERE/'resume.mjs',out/'resume')
    print('Core audit and original 20 passed. Starting Level 2.', flush=True)
    replay(out/'level2',records)
    results = overview(out)
    write(out/'results.json',results)
    if results != read(HERE/'shared/results.json'):
        raise SystemExit('Qualification changed. Compare results.json before reviewing a new draft.')
    write(out/'level2/ranking.json',read(RANKING))
    render(out)
    print('Passed both levels on',results['version'],results['sha256'])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Qualification requires Python assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,help='Retain records and tables outside the repository')
    args = parser.parse_args()
    if args.out:
        qualify(args.out.resolve())
    else:
        with TemporaryDirectory() as temp:
            qualify(Path(temp).resolve())
