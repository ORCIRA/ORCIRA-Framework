"""Offline writer desks and neutral readback sessions. No scoring key in participant files."""
from dispatch import *
from freeze import CORE
import json, subprocess
candidate=here.parent/'v8r1'
cases=read(inp/'evidence.json')
definition=read(graph)
def text(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def writer(p,case):
    # Reuse the exact earlier desk. Only substitute the designated packet.
    template=(candidate/'desk.template.html').read_text()
    checker='\n'.join(f.read_text().replace('export function ','function ').replace('export async function ','async function ')
                      for f in [here.parent/'v8/analyst.mjs',candidate/'handoff.mjs'])
    data=dict(graph=definition,digest=CORE,packets=[case])
    p.write_text(template.replace('/*DATA*/',text(data)).replace('/*CHECKER*/',checker))
def reader(p,label,tasks):
    template=(here/'human-review.html').read_text()
    assert template.count('/*DATA*/')==1
    data=dict(label=label,version=definition['version'],tasks=tasks)
    p.write_text(template.replace('/*DATA*/',text(data)))
def sessions(out,returns=None):
    sources=load()
    out.mkdir(exist_ok=True,parents=True)
    if returns:
        for r in 'JS':
            for i,packet in enumerate(cases):
                name=returns/f'{r}{i+1}.json'
                subprocess.run(['node',str(here/'audit.mjs'),'--check',str(name)],check=True,stdout=subprocess.DEVNULL)
                record=read(name)
                if record['id']!=packet['id']:raise ValueError('Wrong participant assignment '+str(name))
                q={v['id'].split(':')[-1]:v['prompt'] for v in definition['questions']}
                t=sources[packet['id'],r]
                t.update(record={k:record[k] for k in ['id','steps','findings','handoff','stuck']},
                         prompts={s['q']:q[s['q']] for s in record['steps']})
    roster={}
    for i,c in enumerate(cases):
        writer(out/f"Author-{i+1}.html",c)
        for j,r in enumerate('JS'):
            slot=r+str(i+1)
            tasks=[]
            for offset,src in enumerate(ROLES,1):
                p=cases[(i+offset)%6]
                report=sources[p['id'],src]
                tasks.append({**report,'exhibits':p['exhibits'],'token':token(slot+report['token']+('live' if returns else 'pilot'))})
            shift=(i+j)%3
            tasks=tasks[shift:]+tasks[:shift]
            label=token('session-'+slot+('live' if returns else 'pilot'))
            reader(out/f'Read-{label}.html',label,tasks)
            roster[slot]=dict(label=label,author=c['id'],mode='mixed' if returns else 'AI sources',
              files=[f"Author-{i+1}.html",f'Read-{label}.html'],
              reads=[dict(caseId=t['caseId'],token=t['token'],source=ROLES[((int(t['caseId'][1:])-1-i)%6)-1]) for t in tasks])
    write(out/'facilitator.json',roster)
    doc=(here/'Facilitator.md').read_text()
    if returns:
        doc=doc.replace('The enclosed reader sessions use AI-authored records.', 'These sessions combine supplied junior and senior handoffs with an autonomous AI handoff.')
    doc+='\n## Private assignment list\n\n| Slot | Investigator file | Reader file |\n| --- | --- | --- |\n'
    for slot,s in sorted(roster.items()):
        a,b=s['files']
        doc+=f'| {slot} | [{a}]({a}) | [{b}]({b}) |\n'
    (out/'START.md').write_text(doc)
if __name__=='__main__':sessions(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
