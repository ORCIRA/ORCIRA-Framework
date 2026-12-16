"""Rerun the same scoped probes on both pinned definitions, outside the review archives."""
from hashlib import sha256
import json,sys,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[3]
def compare():
    def require(test,reason):
        if not test:raise ValueError(reason)
    rows={}
    with TemporaryDirectory() as d:
        tmp=Path(d)
        for filename in ('inherited.sha256','graph-inputs.sha256'):
            for line in (HERE/filename).read_text().splitlines():
                sha,key=line.split('  ')
                src=(HERE/key).resolve()
                if src.suffix not in ('.mjs','.json'):continue
                dst=tmp/src.relative_to(BASE)
                dst.parent.mkdir(exist_ok=True,parents=True)
                raw=src.read_bytes()
                require(sha256(raw).hexdigest()==sha,'file drift')
                dst.write_bytes(raw)
        src=tmp/HERE.parent.relative_to(BASE)/'paths.mjs'
        fixture=src.read_text()
        for name in ('v11','v12'):
            text=fixture
            if name=='v12':
                for module in ('fixtures','eligibility','validate'):
                    require(text.count('../v11/'+module+'.mjs')==1,'import sites')
                    text=text.replace('../v11/'+module+'.mjs','../v12/'+module+'.mjs')
                require('../v11/' not in text,'residual baseline')
                src.write_text(text.replace('draft.11','draft.12'))
            out=tmp/name
            out.mkdir()
            subprocess.run(['node',src,out],check=True,stdout=subprocess.PIPE)
            state=json.loads((out/'structure.json').read_text())
            require(state['pin']==sha256((HERE.parents[1]/name/'shared/core.definition.json').read_bytes()).hexdigest(),'graph pin')
            require(state['observedChecks']==31876 and state['misses']==0,'probe failure')
            require(state['contexts']==532 and state['edges']==1404,'graph coverage')
            events={}
            for kind,expected in [('witnesses',532),('links',1404),('misses',0)]:
                raw=(out/(kind+'.json')).read_bytes()
                require(len(json.loads(raw))==expected,'unexpected route count')
                events[kind]=sha256(raw).hexdigest()
            rows[name]=dict(structure=state,traces=events)
    require(rows['v12']['structure']==json.loads((HERE.parent/'scope/data/structure.json').read_text()),'reference totals')
    require(rows['v11']['traces']==rows['v12']['traces'],'route or witness changes')
    return rows

if __name__=='__main__':
    out=HERE/'data/routes.json'
    result=compare()
    if sys.argv[1:]==['record']:
        with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
    if result!=json.loads(out.read_text()):raise ValueError('trace digest mismatch')
    print('matched both versions, 532 question traces and 1,404 link traces, 31,876 structural checks per version')
