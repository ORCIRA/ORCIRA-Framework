from pathlib import Path
import re

def check(folder):
    tags=re.findall(r'^## ([a-f0-9]{12})$',(folder/'accounts.txt').read_text(),re.M)
    rows=(folder/'decisions.txt').read_text().splitlines()
    if not tags or len(set(tags))!=len(tags) or len(tags)!=len(rows):raise ValueError('record count')
    out={}
    for pos,(t,line) in enumerate(zip(tags,rows),1):
        key,v,q,note=map(str.strip,line.split('|'))
        if (t!=key or q not in ('certain','unsure') or len(note)<12 or
            (v!='X' and (not v or v!=''.join(sorted(set(v))) or not set(v)<=set('ABCDEFGH')))):
            raise ValueError('format line '+str(pos))
        out[key]=[v,q]
    return out

if __name__=='__main__':
    results=check(Path.cwd())
    print('items',len(results),'unsure',sum(row[1]=='unsure' for row in results.values()))
