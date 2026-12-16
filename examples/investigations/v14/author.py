"""Compile the claim checklist on the frozen draft.11 graph."""
import sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v10'))
from catalog import factor,compile_graph
PARENT='8bfef45a2e0e7ac218dc01e9377925aa5d46a197c8f1d9b94690c9ebe0146003'
VERSION='4.0.0-draft.14'
CHECKLIST={
    'version':1,
    'beforeEvidence':[
        'What exactly does the alert say happened? Turn each material statement into its own short yes/no question. Repeat for each named item, person, system or stage whose answer could differ.',
        'What would have to be true for that statement to hold? Separate what a record showed, what actually happened and any claim that two observations are linked. Ask the specific questions the alert calls for, including plausible alternative explanations.',
        'Keep the named subject, action, location, version, time, units and comparison where stated. Preserve useful first questions. Drop duplication and unrelated checks. Choose the graph test after phrasing the question.'
    ],
    'withEvidence':[
        'Check your list against the evidence. Answer each material question directly, including newly revealed ones. Avoid extra proxy findings. When the selected graph test asks something different, choose the right test or report a gap.',
        'Can a reader verify each answer for this exact subject, version and interval? A label or a nearby event alone cannot prove the underlying action. If unresolved, name the missing fact and what would settle it.'
    ],
    'grantsEntry':False,'suppliesProof':False
}

def generate(check=True):
    raw=(HERE.parent/'v11/shared/core.definition.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PARENT:raise ValueError('wrong parent')
    graph=json.loads(raw)
    metadata=graph['metadata']
    metadata['derivedFrom']=dict(version=graph['version'],sha256=PARENT)
    metadata['layers'][0]['version']=graph['version']=VERSION
    metadata['claimChecklist']=CHECKLIST
    catalog=factor(graph)
    if compile_graph(catalog)!=graph:raise ValueError('round trip')
    folder=HERE/'shared';folder.mkdir(exist_ok=True)
    for k,d in [('catalog',catalog),('definition',graph)]:
        raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
        target=folder/f'core.{k}.json'
        if check:
            if target.read_bytes()!=raw:raise ValueError('drift in '+k)
        else:target.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()
if __name__=='__main__':print(generate('--write' not in sys.argv))
