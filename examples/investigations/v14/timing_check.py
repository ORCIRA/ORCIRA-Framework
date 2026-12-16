from pathlib import Path
import json
def parse(folder):
    spec=json.loads((folder/'spec.json').read_bytes())
    decisions={}
    for i,((tag,alert),line) in enumerate(zip(spec,(folder/'decisions.txt').read_text().splitlines(),strict=True),1):
        code,rating,phrase,note=map(str.strip,line.split('|'))
        if (code!=tag or code in decisions or rating not in ('A','B','E','H') or not 15<=len(note)<=250 or
                not (phrase=='-' and rating in ('E','H') or 3<=len(phrase)<=100 and phrase in alert)):
            raise ValueError('check position '+str(i))
        decisions[code]=rating
    return decisions
if __name__=='__main__':print(len(parse(Path.cwd())))
