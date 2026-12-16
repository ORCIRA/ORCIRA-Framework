"""Export aggregate results and an explicit allowlist of pinned methods. No role folders."""
from decision import *
from public7 import verify
import importlib.util
spec=importlib.util.spec_from_file_location('scope_export',BASE/'package.py')
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
from zipfile import ZipFile,ZIP_DEFLATED
from tempfile import TemporaryDirectory

PYTHON='batch commission commitments decision dispatch inspect7 links paired panels7 public7 release7 reserve7 start test_emergence timing trigger'.split()
DOCS='BOUNDARIES CHECKPAIR DEVELOPMENT INVENTORY LATER README REGISTER RESULTS SPECIAL'.split()
PINS='boundaries commission decisions dispatch start verification'.split()
DATA='admission carry counts cues estimates recount source summary timing detail'.split()

def inputs():
    paths=previous.files()+[STUDY/(k+'.py') for k in PYTHON]+[STUDY/(k+'.md') for k in DOCS]
    paths+=[STUDY/(k+'.sha256') for k in PINS]+[STUDY/'data'/(k+'.json') for k in DATA]
    paths+=[STUDY/x for x in ['recount7.mjs','themes.txt','detail.py','source7.py','cues.py']]
    paths+=[STUDY.parent/x for x in ['cohort.py','qualification.py','test_gate.py','GATE.md']]
    require(len(paths)==len(set(paths)) and all(f.is_file() and not f.is_symlink() for f in paths),'missing file')
    return paths

def release(root,first,h4,s5,s6,out,zpath):
    pins()
    verify(STUDY/'data')
    words=previous.forbidden(root,first,h4,s5)|previous.forbidden(s6,first,h4,s5)
    for d in (s6,root):
        for filename in ('pairs.out','trigger.txt','scope.txt','challenge.txt','match.txt','review.txt','opening.txt','rulings.txt'):
            for path in d.glob('*/'+filename):
                for row in path.read_text().splitlines():
                    words.update(v.strip().casefold() for v in row.split('|') if len(v.strip())>24 and ' ' in v)
    paths=inputs()
    require(not list(out.iterdir()) and not zpath.exists(),'new output path required')
    previous.scan(paths,words)
    for src in paths:
        dest=out/'methods'/src.relative_to(STUDY.parents[1])
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,dest)
    report=(STUDY/'RESULTS.md').read_text().replace('](','](methods/qualification3000/emergence/')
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
