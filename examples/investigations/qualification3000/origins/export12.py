"""Export an explicit allowlist. The study material and reviewer folders stay offline."""
from replay12 import HOME as HERE,read,require,digest,manifest,verify,batch
from release9 import previous
import catalog12
from zipfile import ZipFile,ZIP_DEFLATED,ZipInfo
from tempfile import TemporaryDirectory
from pathlib import Path
import os,sys,shutil,re

BASE=HERE.parents[3]
FILES="""ADMISSION.md gate12.py test_prospective.py test_outcomes.py outcomes12.py admission.sha256 CATALOG.md CATALOG-RESULTS.md RECORDS.md REGISTER.md SHORT.md SPECIAL.md RESULTS.md README.md
audit12.py carry12.py catalog12.py commission12.py compare12.py evaluate.py generate12.py intake12.py
links12.py progress12.py public12.py ready.py reconcile12.mjs recount12.mjs replay12.py score12.py selection12.py
test_policies.py themes.txt export12.py design.sha256 inherited.sha256 methods.sha256 catalog.sha256
intake.sha256 release.sha256""".split()
AGGREGATE="""counts summary estimates discovery timing carry detail corrections sensitivity recount
screen order selection catalog""".split()

def inputs():
    pinned=set()
    for pin in sorted(HERE.glob('*.sha256')):
        for line in pin.read_text().splitlines():
            sha,name=line.split('  ')
            p=HERE/name
            require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(BASE)
                    and digest(p)==sha,'input digest '+p.name)
            if pin.name=='inherited.sha256':pinned.add(p.resolve())
    require(len(pinned)==376,'pinned dependencies')
    entries=[HERE/n for n in FILES]+[HERE/'data'/(n+'.json') for n in AGGREGATE]
    entries.extend(pinned)
    require(len(set(entries))==len(entries),'duplicate input')
    require(all(f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(BASE)
                and f==f.resolve() for f in entries),'invalid input')
    return sorted(entries)

def private_phrases(root,first,h4,s5,*prior):
    words=set()
    for d in (*prior,root):
        words.update(previous.forbidden(d,first,h4,s5))
        for role in ('supplement','trigger','match','pairs.out','decisions','delta','challenge',
                     'review','rulings','additions','scope','opening','records','keys'):
            for p in d.glob('*/'+(role if '.' in role else role+'.txt')):
                for line in p.read_text().splitlines():
                    words.update(z.strip().casefold() for z in line.split('|') if len(z.strip())>24 and ' ' in z)
        if (d/'new-plans.json').exists():
            for row in read(d/'new-plans.json').values():
                for v in row:
                    if len(v.strip())>6:words.add(v.strip().casefold())
    for file in root.glob('[PQW]?/plans.txt'):
        for row in batch.plans(file.parent).values():
            words.update(v.strip().casefold() for v in row if len(v.strip())>6)
    return words

def package(root,*args):
    *prior,out,archive=args
    require(len(prior)==8 and not out.exists() and not archive.exists(),'new output required')
    verify()
    catalog12.check(read(HERE/'data/catalog.json'))
    signature=manifest(root,False)
    paths=inputs()
    words=private_phrases(root,*prior)
    previous.scan(paths,words)
    prefix='methods/'+str(HERE.relative_to(BASE))+'/'
    report=re.sub(r'\]\((?!https?://|#)',']('+prefix,(HERE/'RESULTS.md').read_text())
    with TemporaryDirectory(dir=out.parent) as t:
        stage=Path(t)/'checkpoint'
        for f in paths:
            dst=stage/'methods'/f.relative_to(BASE)
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(f,dst)
            require(digest(dst)==digest(f),'copy mismatch')
        (stage/'REPORT.md').write_text(report)
        previous.scan([stage/'REPORT.md'],words)
        for note in (stage/'REPORT.md',stage/prefix/'README.md'):
            for link in re.findall(r'\]\((?!https?://|#)([^)#]+)',note.read_text()):
                dest=(note.parent/link).resolve()
                require(dest.is_relative_to(stage.resolve()) and dest.is_file(),'bad report link '+link)
        items=sorted(f for f in stage.rglob('*') if f.is_file())
        require(len(items)==len(paths)+1,'unregistered file')
        check=stage/'MANIFEST.sha256'
        check.write_text(''.join(digest(f)+'  '+str(f.relative_to(stage))+'\n' for f in items))
        temp=Path(t)/'study.zip'
        with ZipFile(temp,'x') as z:
            for f in [*items,check]:
                info=ZipInfo(str(f.relative_to(stage)),(2026,12,16,0,0,0))
                info.external_attr=0o100644<<16
                z.writestr(info,f.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
        with ZipFile(temp) as z:
            require(z.testzip() is None and len(z.namelist())==len(items)+1,'zip contents')
            z.extractall(Path(t)/'copy')
            for f in [*items,check]:require(digest(f)==digest(Path(t)/'copy'/f.relative_to(stage)),'archive drift')
        require(manifest(root,False)==signature,'private archive drift')
        stage.rename(out)
        with archive.open('xb') as target:target.write(temp.read_bytes())
    print('checked',len(items),'files against',len(words),'private phrases, zip digest',digest(archive))

if __name__=='__main__':
    os.umask(0o077)
    package(*map(Path,sys.argv[1:]))
