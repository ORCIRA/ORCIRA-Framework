"""Preserve the draft.16 graph and sharpen the proof requirements."""
from pathlib import Path
import json,sys,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v10'))
from catalog import factor,compile_graph,PREFIX as P
PARENT='8f0254155b13001ca0082efe0b704dc9fdc54c2c763fbeaeec47714c4d39d04a'
VERSION='4.0.0-draft.17'
def build():
    raw=(HERE.parent/'v16/shared/core.definition.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PARENT:raise ValueError('draft.16 drift')
    g=json.loads(raw)
    g['metadata']['derivedFrom']=dict(version=g['version'],sha256=PARENT)
    g['version']=g['metadata']['layers'][0]['version']=VERSION
    policy=g['metadata']['investigationRequirements']
    policy.update(
        scope='For each reported event, keep the exact subject, action, item and time range. Check time zones and bounds before comparing clocks.',
        activation='What evidence would confirm or contradict the reported event? Who or what else could be affected, and how would you tell?',
        completion='Answer each material question. If the evidence cannot settle it, state what is unknown and the specific record that would settle it.',
        navigation='An alert suggests a question. Prove each yes or no with a current exhibit or a finding grounded in one. Separate what a record says from what actually happened.',
        revision='Recheck findings using replaced records, including indirect dependencies. Cite the new evidence even if your answer stays the same.')
    for q in g['questions']:
        q['metadata']['layerVersion']=VERSION
        if q['id']==P+'statement':
            q['metadata']['usage']='Read the cited version of the exhibit. The alert alone cannot prove even a statement. A quotation alone cannot establish an event, a measured impact or its cause.'
    return g
def generate(write=False):
    g=build();catalog=factor(g)
    if compile_graph(catalog)!=g:raise ValueError('catalog roundtrip')
    for k,obj in [('catalog',catalog),('definition',g)]:
        path=HERE/'shared'/f'core.{k}.json'
        raw=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode()
        if write:path.parent.mkdir(exist_ok=True);path.write_bytes(raw)
        if path.read_bytes()!=raw:raise ValueError('drift '+k)
    return hashlib.sha256(raw).hexdigest()
if __name__=='__main__':print(generate('--write' in sys.argv))
