"""Complete offline development replay. No analyst agents or external services."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1]).resolve()
if not __debug__ or any(out.iterdir()):
    raise ValueError('Use a fresh directory with Python checks enabled')
for pin in ('design.sha256','overlap.sha256','candidate.sha256'):
    for line in (root/pin).read_text().splitlines():
        code,file=line.split('  ')
        if sha256((root/file).read_bytes()).hexdigest()!=code:
            raise ValueError('Pinned input changed '+file)

def run(*args,cwd=root):
    subprocess.run(args,cwd=cwd,check=True)

def py(*args,cwd=root):
    run(sys.executable,'-B',*args,cwd=cwd)

py('author.py','--check')
with TemporaryDirectory() as tmp:
    work=Path(tmp)/'framework'
    py('trial/stage.py',work)
    src=work/'examples/investigations'
    q=src/'qualification3000'
    c=src/'v12'
    replay=Path(tmp)/'replay'
    run('sh','reproduce.sh',replay,cwd=src/'v11')
    run('node','--test',*sorted(c.glob('*.test.mjs')),cwd=c)
    py('test_qualification.py',cwd=q)
    py('cohort.py',out/'ledger.json',cwd=q)
    py('trial/overlap.py',out,cwd=c)
    run('node','trial/choices.mjs',replay/'study.json',out,cwd=c)
    py('trial/audit.py',replay,out,cwd=c)
    run('node','trial/controls.mjs',out,cwd=c)
    checks=out/'checks'
    checks.mkdir()
    run('node','paths.mjs',checks,cwd=q)
    py('calibration.py',checks,cwd=q)
    def read(file):
        return json.loads((out/file).read_bytes())
    structure=read('checks/structure.json')
    calibration=read('checks/guide.json')
    assert structure['pin']==read('controls.json')['pin']
    assert not structure['misses'] and structure['observedChecks']==31876
    assert [v['ordinal'] for v in calibration['exceptions']]==[1833]
    last=calibration['nested'][-1]
    assert (last['raw_pass'],last['grouped_pass'],last['qualified'])==(2999,3000,0)
    assert read('ledger.json')['admitted']==0
    print('Reproduced development checkpoint at',out)
