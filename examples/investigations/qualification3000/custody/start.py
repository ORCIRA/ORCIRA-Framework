"""Check screen, fidelity and locked assignments together before issuing a plan receipt."""
from session import *
from subprocess import run
def freeze(root):
    for filename in ['screen.py','sample.py','fidelity.py']:
        run([sys.executable,'-B',str(HERE/filename),str(root)],check=True)
    rows=setup(root)
    assert len(rows)==25
    plan=run([sys.executable,'-B',str(HERE/'register_next.py'),str(root)],capture_output=True,text=True)
    if plan.returncode:raise ValueError(plan.stderr)
    save(HERE/'registration.sha256',plan.stdout.encode())
    print(plan.stdout.strip())
if __name__=='__main__':freeze(Path(sys.argv[1]))
