"""Construct exhibits from historical, public, aggregate records. No people, contacts or instructions."""
from screen import *
from sample import sample
HERE=Path(__file__).resolve().parent
base=HERE.parent/'archive'
sys.path.insert(0,str(base))
from prepare import write,read as load
from adjudicate import parse,compare
def ordering(root):
    rows=read(root)
    chosen=[line.split('|') for line in (root/'Independent/selected.txt').read_text().splitlines() if line.strip()]
    options={json.loads(x)[0] for x in (root/'Independent/choices.txt').read_text().splitlines()}
    assert len(chosen)==25 and {int(i) for i,m,w in chosen}<=options
    assert all(len({rows[int(i)][k] for i,m,w in chosen})==25 for k in ('submission_date','name','description'))
    key=lambda i:sha(json.dumps(rows[int(i)],sort_keys=True).encode())
    cases={};origins={}
    for j,(i,m,w) in enumerate(sorted(chosen,key=lambda v:key(v[0]))):
        r=rows[int(i)]
        c='ABCDE'[j//5]+f'{j%5+1:02}'
        s=r['description'].replace(r['name'],'the organization')
        origins[c]=dict(index=int(i),event=key(i),pattern=m.strip(),rationale=w.strip(),
            entity=sha(normalized(r['name']).encode()),name_prefix=sha(normalized(r['name'])[:12].encode()))
        cases[c]=dict(day=r['submission_date'],kind=r['entity_type'],source=s,
                label=r['breach_type'],medium=r['breach_location'],pop=r['individuals_affected'])
    for letter in 'ABCDE':
        group=[c for c in cases if c[0]==letter]
        changed=min(group,key=lambda c:sha(('revisions/'+origins[c]['event']).encode()))
        for c in group:origins[c]['revised']=c==changed
    return cases,origins
def assemble(root):
    cases,meta=ordering(root)
    curated=load(root/'excerpts.json')
    out={}
    for c,s in cases.items():
        rec=curated[c]
        assert len(rec)>=1
        exhibits=[('Classification','The report classifies this episode as '+s['label']+'. Recorded information location or medium: '+s['medium']+'.'),
            ('Population','The reporting entity is classified as '+s['kind']+'. The register lists '+s['pop']+' individuals affected.')]
        for j,fact in enumerate(rec):
            assert '|' not in fact and not re.search(r'@|https?:|\b\d{6,}\b',fact)
            exhibits.append(('Narrative '+str(j+1),fact))
        sources={chr(66+i):dict(label=l,text=t) for i,(l,t) in enumerate(exhibits)}
        out[c]=dict(code=c,org='Reporting entity',day=s['day'],interval='submission date only, no timestamp in',
            mechanism=meta[c]['pattern'],alert=load(root/'alerts.json')[c],sources=sources)
    assert len({p['alert'] for p in out.values()})==25
    for letter in 'ABCDE':
        text=[]
        for c,p in out.items():
            if c[0]!=letter:continue
            text.append(c+' | '+p['day']+' submitted | '+p['alert']+' | '+('SIMULATED REVISIONS' if meta[c]['revised'] else 'INITIAL ONLY'))
            text.extend(k+' '+s['text'] for k,s in p['sources'].items())
            text.append('')
        folder=root/('Author'+letter)
        write(folder/'facts.txt','\n'.join(text))
        write(folder/'TASK.md',(HERE/'AUTHOR.md').read_text())
    for name,r in [('records',out),('origins',meta)]:
        write(root/(name+'.json'),json.dumps(r,ensure_ascii=False,sort_keys=True))
def blind(root,part):
    rows=parse(root,part);lines=[]
    for c,p in rows.items():
        lines.append(c+' | submitted '+p['day']+' | Alert: '+p['alert'])
        lines.extend(k+' '+v['text'] for k,v in p['sources'].items())
        lines.extend(v['id']+' replaces '+v['withdraws']+' / '+v['text'] for v in p['updates'])
        lines.extend(c+str(j)+' | '+q['text'] for j,q in enumerate(p['claims'],1))
        lines.append('')
    folder=root/('Check'+part)
    write(folder/'blind.txt','\n'.join(lines))
    write(folder/'TASK.md',(HERE/'BLIND.md').read_text())
    print(part,sum(len(p['claims']) for p in rows.values()))
