"""Redacted checkpoint package. Use a positive list of files and verify after extraction."""
from pathlib import Path
import tempfile,shutil,zipfile,sys
from assignments import EN,BASE,digest,read,need,audit_input
from public import verify

def package(root,previous,out,archive):
    data=['report.json','corroboration.json','sensitivity.json','origins.json','consensus.json','checks.json','identity.json','resolution.json','correction.json','impact.json','withdrawn.json','opening.json']
    files=['ANCHORS.md','CURATE.md','HOLDOUT.md','SCREEN.md','SECOND.md','SENSITIVITY.md','independent.md',
           'README.md','RESULTS.md','registry.py','sensitivity.py','corroboration.py','reconcile.py','curator.py','origins.py',
           'assignments.py','projections.py','consensus.py','test_reserve.py','aggregate.py','identity.py','public.py','pack.py','LINKAGE.md','MISSING.md','corrected.py','leverage.py','disputes.py','RULINGS.md']
    parent=BASE.parents[1]
    paths=[BASE/f for f in files]+list(BASE.glob('*.sha256'))+[BASE/'data'/f for f in data]
    paths.extend(EN/f for f in ['DESIGN.md','ADJUDICATOR.md','judge.py','adjudication.py','registration.sha256','reader.sha256','AUTHOR.md','READER.md','CHECKER.md','LINEAGE.md','check.py','intake.py',
        'comparison.py','reader.py','lineage.py','lineage_reader.py'])
    paths.extend(parent/f for f in ['qualification3000/PROTOCOL.md','qualification3000/guide_frame.py',
        'qualification3000/shortlist.py','qualification11/GOAL.md','qualification11/SOURCES.md','v12/trial/OVERLAP.md','v11/shared/core.definition.json','v12/shared/core.definition.json'])
    sensitive=[]
    for p in [*audit_input(previous).values(),*read(root/'proposals.json').values()]:
        sensitive.extend([p['alert'],p['org'],p['mechanism']])
        sensitive.extend(v['text'] for v in [*p['sources'].values(),*p['updates'],*p['claims']])
    sensitive.extend(v['premise'] for v in read(root/'assignments.json').values() if v['premise']!='skip')
    sensitive.extend(r['reference'] for r in read(root/'screen1/restricted.json'))
    need(not list(out.iterdir()),'expected a fresh destination')
    for src in paths:
        dest=out/'methods'/src.relative_to(parent)
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(src,dest)
    report=(BASE/'RESULTS.md').read_text()
    for short in ['README.md','../enrollment/RESULTS.md','HOLDOUT.md','SCREEN.md','SECOND.md','SENSITIVITY.md','data/']:
        report=report.replace(']('+short,'](methods/qualification3000/reserve/'+short)
    (out/'REPORT.md').write_text(report+"""

## Verify the redacted arithmetic

Run these commands from the extracted directory with Python 3.11 or later. The source archives, incident lists, role assignments and answer keys remain private. This checks the included counts and method tests. Full re-extraction and review require the restricted records.

```sh
shasum -a 256 -c MANIFEST.sha256
cd methods/qualification3000/reserve
python3 -B public.py
python3 -B -m unittest test_reserve
```
""")
    targets=sorted(f for f in out.rglob('*') if f.is_file())
    need(len(targets)==len(paths)+1,'unexpected files')
    for f in targets:
        text=f.read_text().casefold()
        need(not any(s.casefold() in text for s in sensitive if len(s)>5),'restricted material in '+f.name)
        need(('/'+'users/') not in text and ('/'+'private/') not in text,'local path exposed')
    manifest=out/'MANIFEST.sha256'
    manifest.write_text(''.join(digest(f)+'  '+str(f.relative_to(out))+'\n' for f in targets))
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for f in [*targets,manifest]:
            z.write(f,f.relative_to(out))
    with tempfile.TemporaryDirectory() as folder,zipfile.ZipFile(archive) as z:
        dest=Path(folder)
        z.extractall(dest)
        for f in targets+[manifest]:
            need(digest(f)==digest(dest/f.relative_to(out)),'archive failed')
        verify(dest/'methods/qualification3000/reserve/data')
    print(len(targets),'verified files',digest(archive))

if __name__=='__main__':
    package(*map(Path,sys.argv[1:]))
