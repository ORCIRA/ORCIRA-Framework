"""Produce a methods-only edition or verify the restricted sources in temporary storage."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
import re
import os
import shutil
import subprocess
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'origins'))
import verify12
from export12 import BASE, inputs, digest, require, previous, private_phrases, read
from replay12 import commit

sys.path.insert(0,str(HERE.parent/'separation'))
import package13
sys.path.insert(0,str(HERE.parent/'families'))
import release14
sys.path.insert(0,str(HERE.parent/'distinction'))
import release15
sys.path.insert(0,str(HERE.parent/'reconciliation'))
import release16
SUBFOLDER=HERE.relative_to(BASE)
FILES="""DESIGN.md AREAS.txt SUPPLY.md READER.md JUDGE.md LINKAGE.md README.md RESULTS.md
assess17.py judge17.py judge17_check.py keys17.py link_check.py linkage17.py probe_check.py
register17.py replay17.py review17.py screen17.py supply17.py audit17.py test17.py release17.py verify.sh
comparison.sha256 design.sha256 judge.sha256 supply.sha256 methods.sha256 results.sha256
data/intake.json data/proof.json data/reuse.json data/replay.json""".split()

def sources():
    prev=release16.sources()
    new=[HERE/f for f in FILES]
    pins=set()
    for p in new:
        require(p.resolve()==p and p.is_file() and p.is_relative_to(BASE),'missing registered method '+p.name)
        if p.suffix=='.sha256':
            for line in p.read_text().splitlines():
                sig,name=line.split('  ')
                used=(p.parent/name).resolve()
                require(used in new+prev and sig==digest(used),'method mismatch '+used.name)
                pins.add(used)
    require(pins.intersection(new)=={p for p in new if p.suffix!='.sha256'},'unverified methods')
    require(len(prev+new)==len(set(prev+new)),'duplicate file')
    return sorted(prev+new)


def mirror(out):
    for f in sources():
        target=out/f.relative_to(BASE)
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(f,target)
        require(digest(f)==digest(target),'copy mismatch')


def verify(framework,study,checkpoint,prev,prior,split,observations,*history):
    require(len(history)==9,'missing research archives')
    pins=read(history[-1]/'identity-input.json')['legacy']
    require(len(pins)==30 and commit(pins)=='ac729bcc14043416e9ab2698ff22d6345bf2a40bc91fc3f18ffa6a256abfdce6',
            'historical requirements changed')
    framework=framework.resolve(strict=True)
    with TemporaryDirectory() as name:
        out=Path(name)
        mirror(out)
        for file,expected in pins.items():
            p=framework/file
            require(p==p.resolve() and p.is_relative_to(framework) and p.is_file(),'historical input needed')
            raw=p.read_bytes()
            require(sha256(raw).hexdigest()==expected,'changed historical source')
            dest=out/file
            dest.parent.mkdir(exist_ok=True,parents=True)
            with dest.open('xb') as f:f.write(raw)
        cwd=out/SUBFOLDER
        args=[p.resolve(strict=True) for p in history]
        split=split.resolve(strict=True)
        observations=observations.resolve(strict=True)
        subprocess.run([sys.executable,'-B','-E','-s','../families/replay14.py','verify',prior.resolve(strict=True),
                        split,observations/'history',*args],cwd=cwd,check=True)
        subprocess.run([sys.executable,'-B','-E','-s','../families/descriptive14.py','verify',prior.resolve(strict=True)],
                       cwd=cwd,stdout=subprocess.DEVNULL,check=True)
        subprocess.run([sys.executable,'-B','-E','-s','../distinction/replay15.py','verify',prev.resolve(strict=True),
                        prior.resolve(strict=True),*args],cwd=cwd,check=True)
        subprocess.run([sys.executable,'-B','-E','-s','../reconciliation/replay16.py','verify',checkpoint.resolve(strict=True),
                        prev.resolve(strict=True),prior.resolve(strict=True),split,*args],cwd=cwd,check=True)
        subprocess.run([sys.executable,'-B','-E','-s','replay17.py','verify',study.resolve(strict=True),
                        checkpoint.resolve(strict=True),prev.resolve(strict=True),prior.resolve(strict=True),*args],cwd=cwd,check=True)
        print('Verified historical input digests, restricted assignments and study summaries.')


def package(dest,archive,study,checkpoint,prev,prior,split,observations,*history):
    require(len(history)==9 and not dest.exists() and not archive.exists(),'new package paths needed')
    verify(BASE,study,checkpoint,prev,prior,split,observations,*history)
    words=private_phrases(history[-1],*history[:-1])
    for p in [*split.glob('*/decisions.txt'),*split.glob('*/accounts.txt')]:
        for line in p.read_text().splitlines():
            words.update(z.strip().casefold() for z in line.split('|') if len(z.strip())>23 and ' ' in z)
    for p in (observations/'readers').glob('*/answers.txt'):
        words.update(row.strip().casefold() for row in p.read_text().splitlines())
    for r in read(observations/'readers/packets.json'):
        words.add(r['token'].casefold())
    for name in ['cases','plans','additions','review','rulings','opening','decisions','answers']:
        for p in [*study.glob('*/'+name+'.txt'),*(study/'intake').glob('*/'+name+'.txt'),*checkpoint.glob('*/'+name+'.txt'),*prev.glob('*/'+name+'.txt'),*prior.glob('*/'+name+'.txt')]:
            for line in p.read_text().splitlines():
                words.update(s.strip().casefold() for s in line.split('|') if len(s.strip())>20 and ' ' in s.strip())
    for file in checkpoint.glob('*/sizes.json'):
        words.update(row[0].casefold() for row in read(file))
    for file in checkpoint.glob('*/anchors.txt'):
        words.update(re.findall(r'^Block ([a-f0-9]{10}) ',file.read_text(),re.M))
    for file in [*study.glob('*/evidence.txt'),*checkpoint.glob('*/evidence.txt')]:
        words.update(row.strip().casefold() for row in file.read_text().splitlines() if len(row.strip())>=24)
    for p in study.glob('*/sizes.json'):
        words.update(row if isinstance(row,str) else row[0] for row in read(p))
    for p in (study/'intake').glob('*/accounts.txt'):
        words.update(re.findall(r'^## ([a-f0-9]{12})$',p.read_text(),re.M))
    with TemporaryDirectory(dir=dest.parent) as d:
        base=Path(d)/'release'
        mirror(base/'methods')
        prefix='methods/'+str(SUBFOLDER)+'/'
        (base/'REPORT.md').write_text(re.sub(r'\]\((?!https?://|#)',']('+prefix,(HERE/'RESULTS.md').read_text()))
        files=sorted(f for f in base.rglob('*') if f.is_file())
        require(len(files)==len(sources())+1,'unexpected file')
        previous.scan(files,words)
        for view in [base/'REPORT.md',base/prefix/'README.md',base/prefix/'DESIGN.md',base/prefix/'SUPPLY.md',base/prefix/'RESULTS.md']:
            for name in re.findall(r'\]\((?!https?://|#)([^)#]+)',view.read_text()):
                path=(view.parent/name).resolve()
                require(path.is_relative_to(base.resolve()) and path.is_file(),'broken report link '+name)
        manifest=base/'MANIFEST.sha256'
        manifest.write_text(''.join(digest(f)+'  '+str(f.relative_to(base))+'\n' for f in files))
        zipname=Path(d)/'methods.zip'
        with ZipFile(zipname,'x') as z:
            for f in [*files,manifest]:
                info=ZipInfo(str(f.relative_to(base)),(2026,12,16,0,0,0))
                info.external_attr=0o100644<<16
                z.writestr(info,f.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
        with ZipFile(zipname) as z:
            require(z.testzip() is None and len(z.namelist())==len(files)+1,'archive validation')
            for f in [*files,manifest]:
                require(z.read(str(f.relative_to(base)))==f.read_bytes(),'archive drift')
        base.rename(dest)
        with archive.open('xb') as fp:fp.write(zipname.read_bytes())
    print('Verified',len(files),'files against',len(words),'restricted text patterns. ZIP SHA-256',digest(archive))


if __name__=='__main__':
    os.umask(0o077)
    action,*paths=sys.argv[1:]
    require(action in ('verify','export'),'command')
    (verify if action=='verify' else package)(*map(Path,paths))
