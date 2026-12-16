"""Run prior tests on candidate bytes in an isolated source copy, never in a frozen directory."""
from pathlib import Path
import sys,shutil,subprocess

ORIGIN=Path(__file__).resolve().parents[1]
DEST=Path(sys.argv[1]).resolve()
DEST.mkdir()
def copy(src,relative):
    path=DEST/relative
    path.parent.mkdir(parents=True,exist_ok=True)
    shutil.copytree(src,path,ignore=shutil.ignore_patterns('__pycache__','.DS_Store'))
base=ORIGIN.parents[2]
copy(base/'core/v0.1.0-draft.1','core/v0.1.0-draft.1')
for v in ('v1','v2','v3','v4','v5','v6','v7','v8','v8r1','v9','v10','v11','v12','qualification11','qualification3000'):
    src=ORIGIN.parent/v
    if src.exists():
        copy(src,src.relative_to(base))
local=DEST/ORIGIN.relative_to(base)
for p in (ORIGIN.parent/'v11').glob('*.test.mjs'):
    # The measurement functions and withdrawal algorithm are unchanged.
    s=p.read_text().replace("from './measures.mjs'","from '../v11/measures.mjs'").replace("from './impact.mjs'","from '../v11/impact.mjs'")
    (local/('inherited-'+p.name)).write_text(s)
for f in ['paths.mjs','guide_replay.mjs']:
    p=local.parent/'qualification3000'/f
    s=p.read_text()
    for module in ('fixtures','eligibility','validate','evidence'):
        s=s.replace('../v11/'+module+'.mjs','../v12/'+module+'.mjs')
    p.write_text(s.replace('draft.11','draft.12'))
