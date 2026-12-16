"""Continue the registered matched study. Use the original server, projection and score."""
import materials as m
import run as first
from run import T,h,f,load,save,need,pin,trial,measures,review,score,ARMS
from pathlib import Path
import os,sys
HERE=m.HERE
BLOCKS=range(66,71)
for mod in (first,trial,f,f.base,review,h,score,measures,h.metrics):
    mod.BLOCKS=BLOCKS
sys.path.insert(0,str(m.base))
status=f.module('archive_status',m.base/'interim.py').status
from evaluate import panel,combined,sample
import sensitivity,wording,conflict
status.__globals__['BLOCKS']=BLOCKS
wording.BLOCKS=BLOCKS
first.header="""# Five investigations using archived records
Inert historical operator reports, reduced to anonymous operational facts. Each report describes what one operator stated. Its four extracts are from one retrospective, not independent evidence. The index date is a reference only. Use explicit times and units in the exhibit. Distinguish the reported cause, scope or recovery from an independently measured outcome. U and V are hypothetical replacements only. Do not identify any real party.\n"""
def inputs(root):
    out=[];independent={}
    m.assemble(root)
    for part in 'ABCDE':
        m.blind(root,part)
        checks,pairs=m.compare(root,part)
        independent.update(checks)
        for code,p in m.parse(root,part).items():
            for j,q in enumerate(p['claims'],1):
                t=code+str(j);a,b=pairs[t]
                q.update(author=a[0],reader=b[0],opening='a' if a[0]==b[0]=='a' else 'e')
                if a[1:]!=b[1:] or b[0]=='x':print('difference',t,a,b)
            out.append(p)
    return out,independent
def map_inputs(root,raw):
    ids={};lines=[]
    for n,p in enumerate(raw,326):
        for j,q in enumerate(p['claims']):
            if q['opening']!='a':continue
            tag=pin(['blind prompt',j,n])[:9]
            ids[tag]=[n,j]
            lines.append(' | '.join([tag,p['alert'],q['text']]))
    need(len(ids)==len(lines)>0,'early tests')
    save(root/'question-aliases.json',ids)
    save(root/'Mapping/entries.txt', ('\n'.join(sorted(lines))+'\n').encode())
    return ids
def setup(root):
    raw,independent=inputs(root)
    ids=map_inputs(root,raw)
    prompts=(root/'Mapping/questions.txt').read_text().splitlines()
    for k,line in zip(sorted(ids),prompts,strict=True):
        name,text=line.split('|')
        need(name.strip()==k and text.strip(),'before opening')
    for p in raw:
        for j,q in enumerate(p['claims'],1):
            v=independent[p['code']+str(j)]
            need(v['opening']!='x' and [u['answer']for u in q['key']]==[u['answer']for u in v['key']],'unresolved '+p['code']+str(j))
    save(root/'packets.json',raw);save(root/'independent.json',independent)
    rows=dict(enumerate(raw,326))
    f.base.SEAL=f.SEAL=pin(raw);f.base.HERE=dest=root/'interface'
    for name,src in [('field.py',HERE/'session.py'),('desk.py',T/'desk.py'),('PROTOCOL.md',HERE/'PROTOCOL.md')]:
        save(dest/name,src.read_bytes())
    save(dest/'TASK.md',(first.header+(T/'TASK.md').read_text().split('\n',1)[1]).encode())
    prev=load(root.parent/'core-custody/frozen.json')
    rules={HERE.name+'/'+k:f.digest((HERE/k).read_bytes()) for k in ['screen.py','sample.py','materials.py','session.py','fidelity.py','analyze.py','deliver.py','PROTOCOL.md','register_next.py','AUTHOR.md','BLIND.md','AUDIT.md','EXTRACT.md']}
    for path,value in prev['rules'].items():
        need(f.digest((HERE.parent/path).read_bytes())==value,'legacy file '+path)
    rules.update(prev['rules'])
    for name in ('evaluate.py','interim.py','sensitivity.py','wording.py'):
        rules['archive/'+name]=f.digest((m.base/name).read_bytes())
    save(root/'frozen.json',dict(packets=f.SEAL,graphs=f.DIGEST,assignments=first.allocate(rows),
        key_review=pin(independent),origins=pin(load(root/'origins.json')),rules=rules,questions=pin(prompts)))
    return rows
if __name__=='__main__':
    from subprocess import run
    cmd,root=sys.argv[1],Path(sys.argv[2])
    if cmd=='map':
        raw,_=inputs(root);print('early',len(map_inputs(root,raw)))
    else:
        rows=setup(root)
        if cmd=='serve':
            run([sys.executable,'-B',str(HERE/'register_next.py'),str(root),sys.argv[3]],check=True)
            f.base.print=lambda *a,**kw:print('Ready',flush=True)
            f.base.serve(root,rows)
        elif cmd=='progress':status(root,rows)
        elif cmd=='plans':
            for b in map(int,sys.argv[3:]):sensitivity.project(root,rows,b)
