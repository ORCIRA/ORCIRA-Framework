"""Replay the main study, independent arithmetic, supplementary diagnostics and custody checks."""
from replay import repeat
from diagnostics import profile, check
from custody import phase
from batch import *

def verify(source,first,earlier,last,index,out):
    repeat(source,first,earlier,last,index,out)
    for kind,slot,previous in [('readers','earlier',None),('readers','readers','earlier'),('adjudicators','adjudicators',None)]:
        path='opening-'+slot+'.json'
        shutil.copyfile(source/path,out/path)
        phase(out,kind,False,previous)
    lock(BASE/'data/diagnostics.json',profile(out,last),False)
    check(BASE/'data')
    def census(root):
        return {str(p.relative_to(root)):digest(p) for p in root.rglob('*') if p.is_file() and p.name!='PRIVATE.sha256'}
    files=census(out)
    original=census(source)
    missing=set(original)-set(files)
    require(not set(files)-set(original),'extra outputs')
    require(all(original[k]==h for k,h in files.items()),'digest drift')
    print('files verified',len(files),'extra source files',len(missing))
    require(not missing,'non-replayed file')

if __name__=='__main__':
    os.umask(0o077)
    verify(*map(Path,sys.argv[1:]))
