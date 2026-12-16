"""Export aggregate results and an explicit allowlist of pinned methods. No role folders."""
from decision9 import *
from public9 import verify
import importlib.util
spec=importlib.util.spec_from_file_location('scope_export',BASE/'package.py')
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
from zipfile import ZipFile,ZIP_DEFLATED
from tempfile import TemporaryDirectory

PYTHON='chronology corrections test_corrections additions batch bootstrap commission decision9 detail9 draft history9 inspect_issue intervals keycheck later launch matching opc paired public9 release9 replay9 reserve9 route scores stage9 supplement test_boundaries'.split()
DOCS='CORRECTIONS CHECKPAIR COMPLETENESS DRAFT INSPECT INTERVALS INVENTORY KEYS MATCH README REGISTER RESULTS SECOND SPECIAL'.split()
PINS='correction calculation commission draft interval launch roles source stage verification'.split()
DATA='order corrections carry counts detail discovery estimates intervals opc opc-tables recount summary timing'.split()

def inputs():
    base=STUDY.parents[3]
    deps=(STUDY/'dependencies.txt').read_text().splitlines()
    require(len(deps)==225 and all(not Path(k).is_absolute() and '..' not in Path(k).parts for k in deps),'prior input list')
    paths=[base/k for k in deps]+[STUDY/(k+'.py') for k in PYTHON]+[STUDY/(k+'.md') for k in DOCS]
    paths+=[STUDY/(k+'.sha256') for k in PINS]+[STUDY/'data'/(k+'.json') for k in DATA]
    paths+=[STUDY/x for x in ['hints.mjs','intervals.mjs','windows.test.mjs','recount9.mjs','themes.txt','dependencies.txt']]
    require(len(paths)==len(set(paths)) and all(f.is_file() and not f.is_symlink() and
        f.resolve().is_relative_to(base) for f in paths),'missing file')
    return paths

def release(root,first,h4,s5,s6,s7,s8,screen,out,zpath):
    pins()
    verify(STUDY/'data')
    from detail9 import validate
    validate()
    import intervals,opc,corrections
    corrections.check()
    import chronology
    require(chronology.audit(root)==read(STUDY/'data/order.json'),'local file order')
    intervals.verify(STUDY)
    require(opc.estimate((STUDY/'data/opc-tables.json').read_bytes())==read(STUDY/'data/opc.json'),'table mismatch')
    words=previous.forbidden(root,first,h4,s5)|previous.forbidden(s6,first,h4,s5)|previous.forbidden(s7,first,h4,s5)|previous.forbidden(s8,first,h4,s5)
    for d in (s6,s7,s8,root):
        for filename in ('supplement.txt','additions.txt','pairs.out','trigger.txt','scope.txt','challenge.txt','match.txt','review.txt','opening.txt','rulings.txt'):
            for path in d.glob('*/'+filename):
                for row in path.read_text().splitlines():
                    words.update(v.strip().casefold() for v in row.split('|') if len(v.strip())>24 and ' ' in v)
    for rows in [*read(root/'new-plans.json').values(),*read(s8/'new-plans.json').values()]:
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
    report=(STUDY/'RESULTS.md').read_text().replace('](','](methods/examples/investigations/qualification3000/boundaries/')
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
