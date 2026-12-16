from screen import *
from sample import sample
HERE=Path(__file__).resolve().parent
base=HERE.parent/'archive'
sys.path.insert(0,str(base))
from prepare import write,read as load
from adjudicate import parse,compare
def ordering(root):
    src=read(root/'sources.json')
    chosen=[line.split('|') for line in (root/'Independent/selected.txt').read_text().splitlines() if line.strip()]
    assert len(chosen)==25 and len({src[k]['date']for k,m,w in chosen})==25
    available=sample(root)
    cases={};origins={}
    for j,(k,m,w) in enumerate(sorted(chosen,key=lambda row:src[row[0]]['digest'])):
        assert k in available
        r=src[k]
        c='ABCDE'[j//5]+f'{j%5+1:02}'
        cases[c]=r
        origins[c]=dict(index=k,event=sha(r['url'].encode()),blob=r['digest'],pattern=m.strip(),rationale=w.strip(),entity=r['provider'])
    for l in 'ABCDE':
        group=[c for c in cases if c[0]==l]
        changed=min(group,key=lambda c:sha(('revisions/'+origins[c]['event']).encode()))
        for c in group:origins[c]['revised']=c==changed
    return cases,origins
def extract(root):
    cases,meta=ordering(root);docs=archive(root)
    for l in 'ABCDE':
        out=[]
        for c,p in cases.items():
            if c[0]!=l:continue
            out.append(c+' | index date '+p['date'])
            out.extend(f'{n} {t}' for n,t in enumerate(docs[meta[c]['index']],1) if not re.search('[ぁ-ヿ一-鿿가-힣]',t))
            out.append('')
        write(root/('Source'+l)/'sources.txt','\n'.join(out))
        write(root/('Source'+l)/'TASK.md',(HERE/'EXTRACT.md').read_text())
def audit(root,letters):
    cases,meta=ordering(root);docs=archive(root)
    for l in letters:
        lines=(root/('Source'+l)/'drafts.txt').read_text().splitlines()
        out=[]
        for c in cases:
            if c[0]!=l:continue
            for item in 'ABCDE':
                code,tag,refs,claim=map(str.strip,lines.pop(0).split('|'))
                assert (code,tag)==(c,item) and claim
                pars=docs[meta[c]['index']]
                out.append('Item '+code+' | '+tag+' | '+claim)
                for n in map(int,refs.split(',')):
                    assert 1<=n<=len(pars)
                    out.append(str(n)+' '+pars[n-1])
                out.append('')
        assert not lines
        folder=root/('Audit'+l)
        write(folder/'audit.txt','\n'.join(out))
        write(folder/'TASK.md',(HERE/'AUDIT.md').read_text())
if __name__=='__main__':
    root=Path(sys.argv[1])
    if len(sys.argv)>2:audit(root,sys.argv[2])
    else:extract(root)
def assemble(root):
    cases,meta=ordering(root)
    curated=load(root/'excerpts.json')
    out={}
    labels={}
    for row in (root/'Catalog/labels.txt').read_text().splitlines():
        tag,topic=map(str.strip,row.split('|'))
        assert tag not in labels and topic
        labels[tag]=topic
    assert len(labels)==100
    for c,s in cases.items():
        sources={k:dict(label=labels[c+k],text=t) for k,t in curated[c].items()}
        assert set(sources)==set('BCDE') and len({v['label']for v in sources.values()})==4
        out[c]=dict(code=c,org='Service operator',day=s['date'],interval='archive index date only, no implied time in',
            mechanism=meta[c]['pattern'],alert=load(root/'alerts.json')[c],sources=sources)
    assert len({p['alert'] for p in out.values()})==25
    for letter in 'ABCDE':
        text=[]
        for c,p in out.items():
            if c[0]!=letter:continue
            text.append(c+' | '+p['day']+' index date | '+p['alert']+' | '+('SIMULATED REVISIONS' if meta[c]['revised'] else 'INITIAL ONLY'))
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
        lines.append(c+' | index date '+p['day']+' | Alert: '+p['alert'])
        lines.extend(k+' '+v['text'] for k,v in p['sources'].items())
        lines.extend(v['id']+' replaces '+v['withdraws']+' / '+v['text'] for v in p['updates'])
        lines.extend(c+str(j)+' | '+q['text'] for j,q in enumerate(p['claims'],1))
        lines.append('')
    folder=root/('Check'+part)
    write(folder/'blind.txt','\n'.join(lines))
    write(folder/'TASK.md',(HERE/'BLIND.md').read_text())
    print(part,sum(len(p['claims']) for p in rows.values()))
