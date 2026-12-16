"""Package only redacted results. Scan the prospective files against reserved text before release."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import re,sys,shutil
from intake import read,need,digest,HERE,audit_input,store,commit

PUBLIC=['review.json','positions.csv','selection.json','sensitivity.json','blocks.json','targets.json','custody.json','phrase-sensitivity.json']
def build(sealed,public,zip_path):
    need({f.name for f in public.iterdir()}==set(PUBLIC),'unexpected initial output')
    src=public/'methods'
    study=src/'qualification3000/enrollment'
    study.mkdir(parents=True)
    for p in HERE.iterdir():
        if p.is_file() and p.suffix in ('.md','.py','.sha256'):
            shutil.copyfile(p,study/p.name)
    for rel in ['qualification3000/PROTOCOL.md','qualification11/GOAL.md','qualification11/SOURCES.md',
                'v11/shared/core.definition.json','v12/shared/core.definition.json']:
        (src/rel).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(HERE.parents[1]/rel,src/rel)
    report=(HERE/'RESULTS.md').read_text().replace('](','](methods/qualification3000/enrollment/')
    report+="""

## Redacted audit files

[Initial review](review.json) · [Post-review selection](selection.json) · [Exposure cues](phrase-sensitivity.json) · [Packet commitments](positions.csv) · [Agreement by block](blocks.json) · [Sensitivity](sensitivity.json) · [Target arithmetic](targets.json) · [Custody](custody.json)

The initial review and positions table refer to the point before resolution. Selection is the later decision. The 100 positions awaiting either key or event review at that earlier point are a different count from the final 100 reservations. The hidden keys and evidence are excluded. No private source files are required for these arithmetic checks.

Run from the extracted package with Python 3.11 or newer.

```sh
shasum -a 256 -c MANIFEST.sha256
python3 -B methods/qualification3000/enrollment/verify.py .
(cd methods/qualification3000/enrollment && python3 -B -m unittest test_intake test_resolution)
```
"""
    (public/'REPORT.md').write_text(report)
    secret=[]
    for p in audit_input(sealed).values():
        secret.extend([p['alert'],p['mechanism']])
        secret.extend(x['text'] for x in p['sources'].values())
        secret.extend(x['text'] for x in p['updates'])
        secret.extend(q['text'] for q in p['claims'])
    files=sorted(f for f in public.rglob('*') if f.is_file())
    need(not any(f.is_symlink() for f in files),'unsafe package entry')
    text='\n'.join(p.read_text().casefold() for p in files)
    hits=[n for n,t in enumerate(secret) if t.casefold() in text]
    need(not hits,'remove matched hidden strings before distribution')
    for path in [public/'REPORT.md',*study.glob('*.md')]:
        for url in re.findall(r'\]\(([^)]*)\)',path.read_text()):
            if not url.startswith('https://'):
                need((path.parent/url).is_file(),'missing link '+url)
    scan=dict(reserved_text_entries=len(secret),matched=len(hits),checked_files=len(files),
          scope='Full string matches ignoring case. Secret location, remaining context and information implied by counts are not audited by this scan.')
    store(public/'redaction.json',scan)
    files.append(public/'redaction.json')
    with (public/'MANIFEST.sha256').open('x') as f:
        for p in files:
            f.write(digest(p)+'  '+str(p.relative_to(public))+'\n')
    files.append(public/'MANIFEST.sha256')
    with ZipFile(zip_path,'x',ZIP_DEFLATED,compresslevel=9) as z:
        for p in files:
            z.write(p,p.relative_to(public))
    with ZipFile(zip_path) as z:
        need(z.testzip() is None and len(z.namelist())==len(files),'archive problem')
        for p in files:
            need(z.read(str(p.relative_to(public)))==p.read_bytes(),'archive drift')
    print('Archive checked',len(files),digest(zip_path),scan)

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
