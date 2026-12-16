"""Apply the independent reader's ten specific wording corrections before registration."""
from materials import *
def apply(root):
    folder=root/'Attribution'
    current={}
    for file in ['alerts.json','excerpts.json']:
        p=root/file
        original=folder/('original-'+file)
        if not original.exists():original.write_bytes(p.read_bytes())
        current[file]=load(original)
    excerpts=current['excerpts.json']
    changed=[]
    for line in (folder/'decisions.txt').read_text().splitlines():
        code,answer,note=line.split('|')
        if answer=='ok':continue
        assert answer=='fix'
        text=note.split('“')[1].split('”')[0]
        if 'opening' in note:current['alerts.json'][code]=text
        elif code in ('A05','D03'):
            ss=excerpts[code][0].split('. ')
            ss[0 if code=='A05' else 1]=text.rstrip('.')
            excerpts[code][0]='. '.join(ss).rstrip('.')+'.'
        elif code=='C01':excerpts[code][1]=text+' The files included names, addresses, dates of birth and identifying numbers.'
        else:raise ValueError(code)
        changed.append(code)
    assert len(changed)==10
    for file,obj in current.items():
        path=root/file
        data=json.dumps(obj,sort_keys=True)
        if path.read_bytes()==(folder/('original-'+file)).read_bytes() and data!=path.read_text():
            path.rename(folder/('unadjusted-'+file))
        write(path,data)
    assemble(root)
if __name__=='__main__':apply(Path(sys.argv[1]))
