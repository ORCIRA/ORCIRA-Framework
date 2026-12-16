"""Rebuild the restricted archive from held research inputs and raw submissions."""
from panels import *
from extra import more
from analysis import report
from deletions import deletions
from tempfile import TemporaryDirectory
import shutil

def archive(d,issue=False):
    paths=sorted(p for p in d.rglob('*') if p.is_file() and p!=d/'PRIVATE.sha256')
    need(len(paths)==116 and all(not f.is_symlink() and f.resolve().is_relative_to(d.resolve()) for f in paths),'archive layout')
    checks=''.join(digest(f)+'  '+str(f.relative_to(d))+'\n' for f in paths)
    seal(d/'PRIVATE.sha256',checks,issue)
    return checks

def order(d):
    def m(f):return f.stat().st_mtime_ns
    def times(g):return [m(x) for x in d.glob(g)]
    return dict(registration=max(map(m,[HERE/'registration.sha256',HERE/'panels.sha256']))<=m(d/'sample.json'),
        analysis=m(HERE/'analysis.sha256')<=m(d/'proof.json'),proof=max(times('P*/votes.txt'))<=m(d/'proof.json'),
        discovery=m(d/'proof.json')<=min(times('R*/views.txt')),
        recovery=max(times('R*/votes.txt'))<=m(d/'ratings.json'),
        secondary=m(d/'ratings.json')<=m(HERE/'data/results.json')<=m(HERE/'secondary.sha256')<=min(times('X*/views.txt')),
        extra=max(times('X*/votes.txt'))<=m(d/'extra.json'),
        **{k:max(times(k+'*/views.txt'))<=min(times(k+'*/votes.txt')) for k in 'PRX'})

def reproduce(d,paths):
    pins()
    baseline=archive(d)
    def responses(tmp,role):
        for orig in d.glob(role+'*/votes.txt'):
            dest=tmp/orig.parent.name/'votes.txt'
            need(not dest.exists(),'already present')
            shutil.copyfile(orig,dest)
    with TemporaryDirectory() as tmp:
        scratch=Path(tmp)
        main('issue',scratch,paths)
        responses(scratch,'P')
        main('recover',scratch,paths)
        responses(scratch,'R')
        main('finish',scratch,paths)
        more(scratch,True)
        responses(scratch,'X')
        extra=more(scratch,False)
        seal(scratch/'extra.json',extra,True)
        need(archive(scratch,True)==baseline,'private rebuild')
        s,b,r=[read(scratch/(k+'.json')) for k in ['sample','proof','ratings']]
        seal(HERE/'data/results.json',report(s,b,r),False)
        seal(HERE/'data/removals.json',deletions(s,b,r,extra),False)
    print('Rebuilt 116 files and both public result tables')

if __name__=='__main__':
    os.umask(0o077)
    root=Path(sys.argv[2])
    if sys.argv[1]=='seal':
        marks=order(root)
        need(all(marks.values()),'inspect timing')
        archive(root,True)
        seal(HERE/'data/order.json',dict(checks=marks,private=digest(root/'PRIVATE.sha256')),True)
    need(digest(root/'PRIVATE.sha256')==read(HERE/'data/order.json')['private'],'input archive drift')
    reproduce(root,list(map(Path,sys.argv[3:])))
