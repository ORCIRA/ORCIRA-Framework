"""Verify the retained research releases without touching the pinned code."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import sys
here=Path(__file__).resolve().parent
graph=here.parent/'v8r1/shared/core.definition.json'
CORE='6c45301d40c8e19998b8bb4a45b6012e9aa5f17fed4ad63b48dcd328c7ebc89b'
ZIP='ead12d485edbf4d72da5bb6a40e97501cc28dfc96807fcc109007e5527e6e974'
def digest(b):return sha256(b).hexdigest()
def inventory():
    if digest(graph.read_bytes())!=CORE:raise ValueError('Core bytes differ')
    return {str(f.relative_to(here.parent)):digest(f.read_bytes()) for v in ['v6','v7','v8','v8r1']
        for f in sorted((here.parent/v).rglob('*')) if f.is_file() and '__pycache__' not in f.parts and f.name!='.DS_Store'}
def verify():
    expected={p:h for h,p in [line.split('  ',1) for line in (here/'inputs/frozen-source.sha256').read_text().splitlines()]}
    if inventory()!=expected:raise ValueError('Frozen research files differ from the retained release')
    return len(expected)
if __name__=='__main__':
    if len(sys.argv)>1:
        path=Path(sys.argv[1])
        if digest(path.read_bytes())!=ZIP:raise ValueError('Wrong draft 8.1 source archive')
        with ZipFile(path) as z:
            files=inventory()
            for rel,h in files.items():
                if digest(z.read('draft8-retest/framework/'+rel))!=h:raise ValueError(rel)
            (here/'inputs/frozen-source.sha256').write_text(''.join(f'{h}  {p}\n' for p,h in files.items()))
    print('Verified',verify(),'source files, draft.8.1',CORE)
