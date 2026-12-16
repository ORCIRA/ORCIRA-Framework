"""Keep initial source, blind solution, key comparison and independent identities distinct."""
from pathlib import Path
from check import validate
import hashlib,json,sys,os
HERE=Path(__file__).resolve().parent
PARTS='ABCDE'
def load(p):return json.loads(p.read_bytes())
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    raw=x.encode() if isinstance(x,str) else json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
    if p.exists():assert p.read_bytes()==raw,p
    else:
        with p.open('xb') as fd:fd.write(raw)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def produce(root,part):
    file=root/f'Author{part}/proposals.json'
    return load(root/f'accepted{part}.json' if (root/f'accepted{part}.json').exists() else file)
def blind(root,part):
    raw=produce(root,part)
    assert len(raw)==5
    pages=[]
    for idx,p in enumerate(raw,1):
        validate(p,idx==1)
        lines=[f"{part}{idx} / {p['org']} / {p['day']} / {p['interval']} UTC", "Alert / "+p['alert']]
        lines.extend(f"{k} / {s['label']} / {s['text']}"for k,s in p['sources'].items())
        lines.extend(f"{x['id']} replaces {x['withdraws']} in full / {x['text']}"for x in p['updates'])
        lines.extend(f"{part}{idx}{j} / {q['text']}" for j,q in enumerate(p['claims'],1))
        pages.append('\n'.join(lines))
    folder=root/f'Blind{part}'
    save(folder/'READ.md',(HERE/'BLIND.md').read_text())
    save(folder/'records.txt','\n\n'.join(pages)+'\n')
    print(part,'ready')
def screen(root):
    prior=root.parent/'core-reliability'
    history=(prior/'Independent/prior.txt').read_text()
    extra=(prior/'Independent/selected.txt').read_text()
    assert len(history.splitlines())>=325 and len(extra.splitlines())>=25
    origins={}
    for a in PARTS:
        for i,p in enumerate(produce(root,a),1):
            origins[a+str(i)]=' / '.join((p['org'],p['mechanism'],p['alert']))
    assert len(origins)==25
    folder=root/'Screen'
    save(folder/'earlier.txt',history+'\n'+extra+'\n')
    save(folder/'candidates.txt','\n'.join(k+' / '+t for k,t in origins.items())+'\n')
    print('screen ready')
def compare(root,part):
    data=produce(root,part)
    lines=(root/f'Blind{part}/calls.txt').read_text().splitlines()
    verdicts={};differences={}
    for line in lines:
        tag,timing,*rest,note=map(str.strip,line.split('|'))
        assert tag not in verdicts and timing in ['a','e','x'] and note,line
        verdicts[tag]=(timing,rest,note)
    for i,p in enumerate(data,1):
        for j,q in enumerate(p['claims'],1):
            tag=f'{part}{i}{j}'
            when,answers,note=verdicts[tag]
            assert len(answers)==len(q['key']),(tag,answers)
            for phase,(choice,key) in enumerate(zip(answers,q['key'])):
                ref,refs=choice.lower().split(':')
                assert ref in ['y','n','u','x'] and set(refs.upper())<=set('ACD'+'BUV'[phase]),choice
                if ref!=key['answer'] or when=='x':differences[tag,phase]=[key['answer'],choice,note]
    assert len(verdicts)==sum(len(p['claims']) for p in data)
    return verdicts,differences
if __name__=='__main__':
    os.umask(0o077);root=Path(sys.argv[1])
    for a in sys.argv[2:]:
        if a=='screen':screen(root)
        elif a.startswith('check'):print(a,compare(root,a[-1])[1])
        else:blind(root,a)
