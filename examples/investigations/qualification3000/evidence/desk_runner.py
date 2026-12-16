"""Use the registered module once, including for enrollment verification."""
from workshop import *
from enroll import register
if __name__=='__main__':
    os.umask(0o077)
    root=Path(sys.argv[2]);rows,stamp=register(root)
    assert stamp==(HERE/'registration.sha256').read_text().strip()
    if sys.argv[1]=='serve':
        f.base.print=lambda *a,**kw:print('Ready',flush=True)
        f.base.serve(root,rows)
    else:progress(root,rows)
