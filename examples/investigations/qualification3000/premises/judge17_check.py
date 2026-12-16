from pathlib import Path
import json

def parse(folder):
    out={}
    spec=json.loads((folder/'sizes.json').read_bytes())
    for pos,(line,(tag,options,readings)) in enumerate(zip((folder/'decisions.txt').read_text().splitlines(),spec,strict=True),1):
        name,rating,votes,note=map(str.strip,line.split('|'))
        if not (tag==name and tag not in out and len(rating)==len(options) and len(votes)==len(readings)==2
                and set(rating)<=set('mpiw') and set(votes)<=set('yn') and 16<=len(note)<=400
                and len({v[0] for v,r in zip(options,rating) if r in 'mp'})<=1
                and all(s!='-' or r!='m' for (_,s),r in zip(options,rating))
                and all(r=='n' or rating[i]=='m' for r,i in zip(votes,readings))):
            raise ValueError('check position '+str(pos))
        out[tag]=(rating,votes,note)
    if not out:raise ValueError('empty')
    return out
if __name__=='__main__':print('tests',len(parse(Path.cwd())))
