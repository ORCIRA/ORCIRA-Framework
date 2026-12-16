from pathlib import Path
import json
def parse(folder):
    result={}
    for key,raw in zip(json.loads((folder/'ids.json').read_text()),(folder/'decisions.txt').read_text().splitlines(),strict=True):
        k,v,note=map(str.strip,raw.split('|'))
        if k!=key or v not in {'A','B','C'} or len(note)<10:raise ValueError(key)
        result[k]=v
    return result
if __name__=='__main__':print(len(parse(Path.cwd())))
