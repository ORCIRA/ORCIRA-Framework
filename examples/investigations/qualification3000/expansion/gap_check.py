from pathlib import Path
import json
def parse(folder):
    ids={line.split('\t')[0] for line in (folder/'questions.tsv').read_text().splitlines()}
    out={}
    for i,(tag,line) in enumerate(zip(json.loads((folder/'sizes.json').read_text()),(folder/'decisions.txt').read_text().splitlines(),strict=True),1):
        k,kind,q,note=map(str.strip,line.split('|'))
        if not (k==tag and k not in out and kind in ('fit','missing','mixed','unclear') and
                (q in ids if kind=='fit' else q=='-') and 12<=len(note)<=240):raise ValueError('row '+str(i))
        out[k]=(kind,q)
    return out
if __name__=='__main__':print(len(parse(Path.cwd())))
