"""Bundle the candidate and the CLI's actual checklist logic into the offline desk."""
from pathlib import Path
from hashlib import sha256
import sys,json
home=Path(__file__).resolve().parent
baseline=home.parent/'v8'
def build(out):
    template=(home/'desk.template.html').read_text()
    checker='\n'.join(p.read_text().replace('export function ','function ').replace('export async function ','async function ')
                      for p in [baseline/'analyst.mjs',home/'handoff.mjs'])
    raw=(home/'shared/core.definition.json').read_bytes()
    data=dict(graph=json.loads(raw),digest=sha256(raw).hexdigest(),
              packets=json.loads((baseline/'trial/inputs/evidence.json').read_bytes()))
    assert template.count('/*DATA*/')==template.count('/*CHECKER*/')==1
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    out.write_text(template.replace('/*DATA*/',raw).replace('/*CHECKER*/',checker))
if __name__=='__main__':build(Path(sys.argv[1]))
