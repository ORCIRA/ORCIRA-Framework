"""Bundle the offline human rehearsal with the same compact checker as the CLI."""
from pathlib import Path
import sys,json
here=Path(__file__).resolve().parent
def build(out):
    template=(here/'desk.template.html').read_text()
    checker=(here/'analyst.mjs').read_text().replace('export function ','function ')
    data=dict(review=(here/'review.txt').read_text(),graph=json.loads((here/'shared/core.definition.json').read_bytes()),
              packets=json.loads((here/'trial/inputs/evidence.json').read_bytes()))
    assert template.count('/*DATA*/')==template.count('/*CHECKER*/')==1
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    out.write_text(template.replace('/*DATA*/',raw).replace('/*CHECKER*/',checker))
if __name__=='__main__':build(Path(sys.argv[1]))
