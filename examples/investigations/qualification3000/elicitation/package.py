"""Export a positive file list only. Screen for accidental inclusion of restricted packet text."""
from pathlib import Path
import sys,json,shutil,tempfile,os
from zipfile import ZipFile,ZIP_DEFLATED
from wave import BASE,RES,EN,read,digest,require
sys.path.insert(0,str(BASE))
from public import verify

SCRIPTS=['alert','free','wave','match','mapping','names','panels','custody','rulings','measures','scoring','public','test_study','replay','package','crosscheck','gaps','omission','diagnostics','profile_check']
DOCS=['ALERT','GAPS','CUSTODY','EVIDENCE','FREE','MAP','MEASURES','REGISTER','README','RESULTS']
COMMON=['check.py','comparison.py','intake.py','judge.py','reader.py','adjudication.py','lineage.py','lineage_reader.py',
        'CHECKER.md','LINEAGE.md','READER.md','ADJUDICATOR.md']
HISTORICAL=['assignments.py','projections.py','consensus.py','curator.py','identity.py','corroboration.py','registry.py','HOLDOUT.md','SCREEN.md','SECOND.md','MISSING.md']
ADDITIONAL=['qualification3000/SOURCE-PLAN.md','v12/trial/OVERLAP.md','qualification11/GOAL.md','qualification11/SOURCES.md','qualification3000/PROTOCOL.md','qualification3000/guide_frame.py',
        'qualification3000/shortlist.py','v11/shared/core.definition.json','v12/shared/core.definition.json']
def package(root,previous,holdout,out,zpath):
    from intake import audit_input
    verify(BASE/'data')
    parent=BASE.parents[1]
    private=[]
    for proposals in [audit_input(previous),read(holdout/'proposals.json'),read(root/'proposals.json')]:
        for p in proposals.values():
            private.extend([p['org'],p['alert'],p['mechanism']])
            private.extend(v['text'] for v in [*p['sources'].values(),*p['updates'],*p['claims']])
    private.extend(q for panel in read(root/'plan-lock.json').values() for qs in panel.values() for q in qs)
    for filename in ['review.txt','decisions.txt','ratings.txt','rulings.txt']:
        for file in root.glob('*/'+filename):
            private.extend(row.split('|')[-1].strip() for row in file.read_text().splitlines() if '|' in row and len(row.split('|')[-1].strip())>24)
    private.extend((root/'Q4/later/plans.txt').read_text().splitlines())
    sources=[BASE/(k+'.py') for k in SCRIPTS]+[BASE/(k+'.md') for k in DOCS]
    sources+=[BASE/'recount.mjs',BASE/'themes.txt',*BASE.glob('*.sha256')]
    sources+=[BASE/'data'/(k+'.json') for k in ['counts','estimates','intake','recount','carry','omissions','profile']]
    sources+=[EN/v for v in COMMON]+[RES/v for v in HISTORICAL]+[parent/v for v in ADDITIONAL]
    require(not list(out.iterdir()),'destination must be empty')
    # Screen all chosen files before copying.
    words={q.casefold() for q in private if len(q)>6}
    for f in sources:
        text=f.read_text().casefold()
        require(not any(q in text for q in words),'private text in '+f.name)
        require('/'+'users/' not in text,'local address in '+f.name)
    for f in sources:
        dest=out/'methods'/f.relative_to(parent)
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(f,dest)
    report=(BASE/'RESULTS.md').read_text().replace('](','](methods/qualification3000/elicitation/')
    report+="""

## Offline verification

From this folder use Python 3.11 or newer. Rechecking every individual judgment requires the restricted submissions.

```sh
shasum -a 256 -c MANIFEST.sha256
cd methods/qualification3000/elicitation
shasum -a 256 -c *.sha256
python3 -B -m unittest test_study
python3 -B public.py
python3 -B diagnostics.py
```
"""
    (out/'REPORT.md').write_text(report)
    outputs=sorted(f for f in out.rglob('*') if f.is_file())
    require(len(outputs)==len(sources)+1,'unexpected export')
    manifest=out/'MANIFEST.sha256'
    manifest.write_text(''.join(digest(f)+'  '+str(f.relative_to(out))+'\n' for f in outputs))
    with ZipFile(zpath,'x',ZIP_DEFLATED) as archive:
        for f in [*outputs,manifest]:
            archive.write(f,f.relative_to(out))
    with ZipFile(zpath) as archive,tempfile.TemporaryDirectory() as tmp:
        archive.extractall(tmp)
        for f in [*outputs,manifest]:
            require(digest(f)==digest(Path(tmp)/f.relative_to(out)),'archive mismatch')
    print('verified',len(outputs),'files',len(words),'private strings',digest(zpath))

if __name__=='__main__': package(*map(Path,sys.argv[1:]))
