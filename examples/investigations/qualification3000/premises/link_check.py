from pathlib import Path
import json
def parse(folder):
    out={}
    tags=json.loads((folder/'sizes.json').read_bytes())
    for pos,(tag,line) in enumerate(zip(tags,(folder/'decisions.txt').read_text().splitlines(),strict=True),1):
        name,e,t,g,note=map(str.strip,line.split('|'))
        if not (name==tag and name not in out and all(v in ('s','d','u') for v in (e,t,g)) and
                (e!='s' or t=='s') and 20<=len(note)<=360):
            raise ValueError('check pair '+str(pos))
        out[name]=e+t+g
    if not out:raise ValueError('missing pairs')
    return out
if __name__=='__main__':print('pairs',len(parse(Path.cwd())))
