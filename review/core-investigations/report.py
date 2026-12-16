"""Generate one offline file. No client libraries, network requests or uploaded case data."""
from pathlib import Path
from json import loads,dumps
import csv,sys
from gaps import export,judgments
out=Path(sys.argv[1])
here=Path(__file__).resolve().parent
def load(p): return loads(p.read_bytes())
def scenarios(folder):
    return [c for name in ('mail','identity','cloud','endpoint','services') for c in load(folder/(name+'.json'))]
base=scenarios(here)
candidate=scenarios(out/'candidate/fixtures')
export(candidate,out)
for c in base+candidate:
    for gap,(status,node,note) in zip(c['gaps'],judgments[c['id']]):
        gap.update(status=status,node=node,note=note)
nodes={}
for which in ['baseline','candidate']:
    for n in csv.DictReader((out/which/'questions.csv').open()):
        k=n['id']
        item=nodes.setdefault(k,{'prompt':n['prompt'],'domain':n['domain'],'type':n['entry'],'requires':n['entryEvidence'],
          'criteria':{a:n[a] for a in ('yes','no','unknown')},'fields':n['parameters']})
        item[which]=dict(title=n['title'],cases=n['cases'].split(),primary=n['fromSeven']=='True',entry=n['entry'])
edges=[]
removed={e['id'] for e in load(out/'changes.json')['removed']}
for which in ['baseline','candidate']:
    for e in csv.DictReader((out/which/'routes.csv').open()):
        if which=='baseline' and e['id'] not in removed:continue
        edges.append([e['source'],e['answer'],e['target'],'removed' if which=='baseline' else e['family']])
data=dict(baseline=base,candidate=candidate,nodes=nodes,edges=edges)
page=(here/'report.html').read_text().replace('/*DATA*/null',dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
(out/'ORCIRA-review.html').write_text(page)
