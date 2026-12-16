"""Turn an alert into optional Core questions. No evidence, plans or answer keys are inputs."""
import hashlib,json,re
from pathlib import Path
DIGEST='dbbdaa52e583554fedb8cfcc1494d70642cd72973a947d588c3d222c4b83b835'
raw=Path(__file__).with_name('shared').joinpath('core.definition.json').read_bytes()
if hashlib.sha256(raw).hexdigest()!=DIGEST:raise ValueError('draft.13 drift')
policy=json.loads(raw)['metadata']['openingQuestions']

def suggest(alert):
    if not isinstance(alert,str):raise TypeError('expected alert text only')
    words=re.findall('[a-z]+(?:-[a-z]+)?',alert.lower())
    ranks={}
    for i,w in enumerate(words):ranks.setdefault(w,i)
    options=[]
    for i,rule in enumerate(policy['rules']):
        hits=sorted(set(rule['words']).intersection(ranks),key=ranks.get)
        if not hits:continue
        options.append(((-min(2,len(hits)),ranks[hits[0]],i),dict(cue=hits[0],question=rule['prompt'],
            tests=rule['tests'].copy())))
    return [item for _,item in sorted(options)[:policy['limit']]]

def render(alert):
    return '\n'.join('  '+r['cue']+' → '+r['question']+' ['+' '.join(q.split(':')[-1] for q in r['tests'])+']'
                     for r in suggest(alert))
