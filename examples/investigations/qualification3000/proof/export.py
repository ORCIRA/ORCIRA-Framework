"""Restricted preflight, allowlisted offline replay and archive verification."""
from panels import *
from public import verify
from replay import archive
from zipfile import ZipFile,ZIP_DEFLATED
from tempfile import TemporaryDirectory
import shutil,re

FILES="""
REGISTER.md TASK.md RECOVER.md FURTHER.md INVENTORY.md README.md RESULTS.md ordinary.txt structured.txt
verify.py panels.py analysis.py extra.py deletions.py public.py replay.py derive.py export.py test_proof.py
recount.mjs revision.test.mjs snapshot.mjs revision-profile.mjs sweep.mjs verify.sh
data/order.json data/results.json data/removals.json data/sweep.json
registration.sha256 panels.sha256 analysis.sha256 secondary.sha256 dependencies.sha256 release.sha256
""".split()

def restricted(d):
    archive(d)
    need(digest(d/'PRIVATE.sha256')==read(HERE/'data/order.json')['private'],'private manifest')
    words=set()
    for p in read(d/'sample.json')['rows']:
        words.update(s.casefold() for s in [p['org'],p['question'],p['event'],p['origin'],*p['records'].values()])
    for f in d.glob('*/votes.txt'):
        for row in f.read_text().splitlines():words.add(row.split('|')[-1].casefold())
    return words

def export(d,out,path):
    verify()
    need(not out.exists() and not path.exists(),'fresh outputs')
    words=restricted(d)
    base=HERE.parents[3]
    deps=[(HERE/line.split('  ')[1]).resolve() for line in (HERE/'dependencies.sha256').read_text().splitlines()]
    sources=deps+[HERE/n for n in FILES]
    need(len(sources)==len(set(sources)) and all(p.is_file() and p.resolve().is_relative_to(base) and not p.is_symlink() for p in sources),'inputs')
    data={'methods/'+str(f.relative_to(base)):f.read_bytes() for f in sources}
    report=(HERE/'RESULTS.md').read_text().replace('](','](methods/'+str(HERE.relative_to(base))+'/')
    data['REPORT.md']=report.encode()
    stems={s[:7] for s in words}
    for name,buf in data.items():
        content=buf.decode().casefold()
        common=stems.intersection(content[i:i+7] for i in range(len(content)-6))
        need(not any(s in content for s in words if s[:7] in common) and '/'+ 'users/' not in content,'private text in '+name)
    manifest=''.join(sha256(data[n]).hexdigest()+'  '+n+'\n' for n in sorted(data))
    data['MANIFEST.sha256']=manifest.encode()
    with TemporaryDirectory(dir=out.parent) as tmp:
        root=Path(tmp)
        for name,buf in data.items():
            file=root/name
            file.parent.mkdir(parents=True,exist_ok=True)
            file.write_bytes(buf)
        for file in [root/'REPORT.md',*(root/'methods'/HERE.relative_to(base)).glob('*.md')]:
            for link in re.findall(r'\]\(([^)]+)',file.read_text()):
                if link.startswith(('http:','https:','#')):continue
                target=(file.parent/link.split('#')[0]).resolve()
                need(target.is_file() and target.is_relative_to(root.resolve()),'link '+link)
        with ZipFile(path,'x',ZIP_DEFLATED) as z:
            for name in sorted(data):z.writestr(name,data[name])
        with ZipFile(path) as z:
            need(z.testzip() is None and z.namelist()==sorted(data) and
                all(z.read(k)==v for k,v in data.items()),'archive drift')
        shutil.copytree(root,out)
    print('Verified',len(data)-1,'files against',len(words),'private strings',digest(path))

if __name__=='__main__':export(*map(Path,sys.argv[1:]))
