import json
from pathlib import Path
def parse(folder):
    result={}
    for i,((code,available),line) in enumerate(zip(json.loads((folder/'sizes.json').read_text()),(folder/'key.txt').read_text().splitlines(),strict=True),1):
        tag,a,refs,reason=map(str.strip,line.split('|'))
        if not (tag==code and tag not in result and a in ('y','n','u','h') and
                (refs=='-' and a in ('h','u') or refs and set(refs)<=set(available)) and
                12<=len(reason)<=350):
            raise ValueError('check row '+str(i))
        result[tag]=(a,refs,reason)
    return result
if __name__=='__main__':print(len(parse(Path.cwd())))
