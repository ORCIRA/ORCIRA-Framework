"""Independent, pre-exposure read of the required propositions and possible support."""
import sys
from pathlib import Path
from prepare import read,write
import importlib.util
spec=importlib.util.spec_from_file_location('validator',Path(__file__).resolve().parent.parent/'soc/check.py')
validator=importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)
def parse(root,part):
    origins=read(root/'origins.json')
    rows={k:v for k,v in read(root/'records.json').items() if k[0]==part}
    todo=list(rows)
    for line in (root/('Author'+part)/'key.txt').read_text().splitlines():
        if not line.strip():continue
        fields=[x.strip() for x in line.split('|')]
        if len(fields)==1:
            code=fields[0];assert todo.pop(0)==code
            row=rows[code];live=[set(row['sources'])]
            row['claims']=[];row['updates']=[]
        elif fields[0] in ('U','V'):
            k,prev,txt=fields
            assert origins[code]['revised'] and k=='UV'[len(row['updates'])] and prev in row['sources'] and prev in live[-1] and txt and not row['claims']
            row['updates'].append(dict(id=k,withdraws=prev,text='Simulated correction. '+txt))
            live.append((live[-1]-{prev})|{k})
        else:
            mode,text,why,reason,*answers=fields
            assert (mode=='a' and why=='alert' or mode=='e' and why in row['sources']) and text and reason
            row['claims'].append(dict(opening=mode,text=text,trigger=why,reason=reason,
                key=[validator.verdict(ans,s) for ans,s in zip(answers,live,strict=True)]))
    assert not todo
    for c,p in rows.items():
        assert len(p['updates'])==2*origins[c]['revised'] and 2<=len(p['claims'])<=4 and any(q['opening']=='a' for q in p['claims'])
        effects=set()
        for idx,u in enumerate(p['updates']):
            for q in p['claims']:
                before,after=q['key'][idx:idx+2]
                used=any(u['withdraws'] in s for s in before['sources'])
                now=any(u['id'] in s for s in after['sources'])
                if before['answer']!=after['answer']:
                    assert used or now
                    effects.add((idx,'change'))
                if used and now and before['answer']==after['answer']:effects.add((idx,'renew'))
        if p['updates']:assert any((i,'change') in effects and (1-i,'renew') in effects for i in (0,1)),(c,effects)
    return rows
def packet(root,part):
    rows=parse(root,part)
    out=[]
    for c,p in rows.items():
        out.append(f"{c} | {p['day']} {p['interval']} UTC | Alert: {p['alert']}")
        out.extend(k+' '+v['text'] for k,v in p['sources'].items())
        out.extend(v['id']+' replaces '+v['withdraws']+' / '+v['text'] for v in p['updates'])
        out.extend(c+str(j)+' | '+q['text'] for j,q in enumerate(p['claims'],1))
        out.append('')
    dest=root/('Check'+part)
    write(dest/'blind.txt','\n'.join(out))
    write(dest/'TASK.md',Path(__file__).with_name('BLIND.md').read_text())
    print(part,len(rows),sum(len(p['claims']) for p in rows.values()))
if __name__=='__main__':
    root=Path(sys.argv[1])
    for part in sys.argv[2] if len(sys.argv)>2 else 'ABCDE':
        if (root/('Author'+part)/'key.txt').exists():packet(root,part)

def compare(root,part):
    rows=parse(root,part)
    text=(root/('Check'+part)/'reviewed.txt').read_text().splitlines()
    checks={};pairs={}
    for c,p in rows.items():
        for j,q in enumerate(p['claims'],1):
            token=c+str(j)
            ident,opening,*answers,basis=[s.strip() for s in text.pop(0).split('|')]
            assert token==ident and opening in ('a','e','x') and basis and len(q['key'])==len(answers)
            live=set(p['sources']);ratings=[]
            for phase,(entry,answer) in enumerate(zip(q['key'],answers)):
                if phase:
                    update=p['updates'][phase-1]
                    live.remove(update['withdraws']);live.add(update['id'])
                score=validator.verdict(answer,live)
                ratings.append(score)
            checks[token]=dict(opening=opening,key=ratings,basis=basis)
            def summary(z):return z['opening']+''.join(a['answer'] for a in z['key'])
            pairs[token]=(summary(q),summary(checks[token]))
    assert not text
    return checks,pairs
