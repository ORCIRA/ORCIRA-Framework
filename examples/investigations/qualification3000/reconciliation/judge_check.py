from pathlib import Path
import json

def parse(folder):
    specs=json.loads((folder/'sizes.json').read_bytes())
    lines=(folder/'decisions.txt').read_text().splitlines()
    out={}
    for pos,((code,verdicts),line) in enumerate(zip(specs,lines,strict=True),1):
        tag,bits,reason=map(str.strip,line.split('|'))
        if (code!=tag or tag in out or len(bits)!=len(verdicts) or set(bits)-{'y','n'} or len(reason)<16
            or len({a for a,b in zip(verdicts,bits) if b=='y'})>1):
            raise ValueError('check test '+str(pos))
        out[tag]=[n for n,v in enumerate(bits) if v=='y']
    return out

if __name__=='__main__':print('tested',len(parse(Path.cwd())))
