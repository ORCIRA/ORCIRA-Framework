"""Export aggregate results and an explicit allowlist of pinned methods. No role folders."""
from decision8 import *
from public8 import verify
import importlib.util
spec=importlib.util.spec_from_file_location('scope_export',BASE/'package.py')
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
from zipfile import ZipFile,ZIP_DEFLATED
from tempfile import TemporaryDirectory

PYTHON='additions batch bootstrap commission decision8 detail8 early screen8 history8 inspect_issue later launch matching paired public8 release8 replay8 reserve8 route scores test_discovery'.split()
DOCS='CHECKPAIR INSPECT MATCH MEASURES MIX PARALLEL SCREENING TRIAGE README REGISTER RESULTS SECOND SPECIAL'.split()
PINS='commission input launch roles score library parallel screen verification'.split()
DATA='carry counts detail discovery estimates parallel recount screen summary timing'.split()

def inputs():
    base=STUDY.parents[1]
    deps=(STUDY/'dependencies.txt').read_text().splitlines()
    require(len(deps)==140 and all(not Path(k).is_absolute() and '..' not in Path(k).parts for k in deps),'prior input list')
    paths=[base/k for k in deps]+[STUDY/(k+'.py') for k in PYTHON]+[STUDY/(k+'.md') for k in DOCS]
    paths+=[STUDY/(k+'.sha256') for k in PINS]+[STUDY/'data'/(k+'.json') for k in DATA]
    paths+=[STUDY/x for x in ['parallel.mjs','recount8.mjs','themes.txt','dependencies.txt']]
    paths+=[STUDY.parent/x for x in ['matched.py','test_matched.py','MATCHED.md']]
    lib=[(STUDY/row.split('  ')[1]).resolve() for row in (STUDY/'library.sha256').read_text().splitlines()]
    require(len(lib)==25 and all(p.suffix=='.mjs' and p.is_relative_to(base.parents[1]) for p in lib),'runtime')
    paths.extend(lib)
    require(len(paths)==len(set(paths)) and all(f.is_file() and not f.is_symlink() and
        f.resolve().is_relative_to(base.parents[1]) for f in paths),'missing file')
    return paths

def release(root,first,h4,s5,s6,s7,screen,out,zpath):
    pins()
    verify(STUDY/'data')
    from detail8 import validate
    validate()
    from screen8 import check
    check()
    words=previous.forbidden(root,first,h4,s5)|previous.forbidden(s6,first,h4,s5)|previous.forbidden(s7,first,h4,s5)
    for d in (s6,s7,root):
        for filename in ('additions.txt','pairs.out','trigger.txt','scope.txt','challenge.txt','match.txt','review.txt','opening.txt','rulings.txt'):
            for path in d.glob('*/'+filename):
                for row in path.read_text().splitlines():
                    words.update(v.strip().casefold() for v in row.split('|') if len(v.strip())>24 and ' ' in v)
    for rows in read(root/'new-plans.json').values():
        for q in rows:
            require(isinstance(q,str),'plan format')
            if len(q.strip())>6:words.add(q.strip().casefold())
    for vote in screen.glob('B?/votes.txt'):
        for row in vote.read_text().splitlines():
            if row.strip():words.add(row.split('|')[-1].strip().casefold())
    paths=inputs()
    require(not list(out.iterdir()) and not zpath.exists(),'new output path required')
    previous.scan(paths,words)
    for src in paths:
        dest=out/'methods'/src.relative_to(STUDY.parents[3])
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,dest)
    report=(STUDY/'RESULTS.md').read_text().replace('](','](methods/examples/investigations/qualification3000/discovery/')
    (out/'REPORT.md').write_text(report)
    previous.scan([out/'REPORT.md'],words)
    outputs=sorted(f for f in out.rglob('*') if f.is_file())
    require(len(outputs)==len(paths)+1,'unexpected file')
    manifest=out/'MANIFEST.sha256'
    manifest.write_text(''.join(digest(f)+'  '+str(f.relative_to(out))+'\n' for f in outputs))
    with ZipFile(zpath,'x',ZIP_DEFLATED) as archive:
        for f in [*outputs,manifest]:archive.write(f,f.relative_to(out))
    with ZipFile(zpath) as archive,TemporaryDirectory() as tmp:
        require(archive.testzip() is None,'CRC')
        archive.extractall(tmp)
        for f in [*outputs,manifest]:require(digest(f)==digest(Path(tmp)/f.relative_to(out)),'archive drift')
    print('verified',len(outputs),'files',len(words),'private strings',digest(zpath))

if __name__=='__main__':release(*map(Path,sys.argv[1:]))
