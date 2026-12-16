"""Compare neutral exhibits to the historical source before writing keys."""
from materials import *
def apply(root):
    folder=root/'Attribution'
    alerts={};excerpts={};lines=[]
    cases,_=ordering(root)
    for line in (folder/'drafts.txt').read_text().splitlines():
        code,opening,*facts=map(str.strip,line.split('|'))
        assert code in cases and code not in alerts and opening and facts
        alerts[code]=opening;excerpts[code]=facts
        row=cases[code]
        lines.extend([code+' original | '+row['label']+' | '+row['medium']+' | '+row['pop']+' | '+mask_text(row['source']),
                      'Opening | '+opening]+[str(j)+' | '+t for j,t in enumerate(facts,1)]+[''])
    assert set(alerts)==set(cases)
    write(folder/'check.txt','\n'.join(lines))
    if not (folder/'decisions.txt').exists():return
    seen=set()
    for line in (folder/'decisions.txt').read_text().splitlines():
        code,field,note=map(str.strip,line.split('|'))
        assert code in cases and note and (code,field) not in seen
        seen.add((code,field))
        if field=='ok':continue
        if field=='opening':alerts[code]=note
        else:
            assert 1<=int(field)<=len(excerpts[code])
            excerpts[code][int(field)-1]=note
    assert set(k for k,f in seen)==set(cases)
    # Keep explicit report details when reducing reviewer text to plain language.
    assert 'emailed an attachment containing patient invoices' in cases['A03']['source']
    excerpts['A03'][0]=excerpts['A03'][0].replace('emailed December 2016 invoices','emailed an attachment containing December 2016 invoices')
    assert 'successfully recall one of the five emails' in cases['A01']['source']
    excerpts['A01'][1]+=' The account reports one successful recall among those five messages.'
    for name,obj in [('alerts',alerts),('excerpts',excerpts)]:
        write(root/(name+'.json'),json.dumps(obj,sort_keys=True))
    assemble(root)
def mask_text(s):
    return ' '.join(s.split())
if __name__=='__main__':apply(Path(sys.argv[1]))
