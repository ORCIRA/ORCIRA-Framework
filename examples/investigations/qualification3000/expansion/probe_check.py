from pathlib import Path
import json
def parse(folder):
    ids=json.loads((folder/'sizes.json').read_text())
    out={}
    for i,(tag,line) in enumerate(zip(ids,(folder/'decisions.txt').read_text().splitlines(),strict=True),1):
        k,kind,note=map(str.strip,line.split('|'))
        if k!=tag or k in out or kind not in ('exact','partial','other') or not 12<=len(note)<=240:raise ValueError('row '+str(i))
        out[k]=kind
    return out
if __name__=='__main__':print(len(parse(Path.cwd())))
