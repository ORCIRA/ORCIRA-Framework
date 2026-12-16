from pathlib import Path
import re
def parse(p):
    ids=re.findall('^## ([0-9a-f]{12})$',(p/'pairs.txt').read_text(),re.M)
    rows=(p/'decisions.txt').read_text().splitlines()
    out={}
    for i,(line,k) in enumerate(zip(rows,ids,strict=True)):
        tag,x,y,z,note=map(str.strip,line.split('|'))
        if tag!=k or len(note)<16 or not all(s in ('y','n','u') for s in [x,y,z]):
            raise ValueError('row '+str(i+1))
        out[k]=(x,y,z)
    if len(out)!=80:raise ValueError('incomplete')
    return out
if __name__=='__main__':print('Completed',len(parse(Path.cwd())))
