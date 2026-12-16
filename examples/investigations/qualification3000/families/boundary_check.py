from pathlib import Path
import re

def parse(folder):
    review=(folder/'VERIFY.md').is_file()
    keys=re.findall(r'^## ([a-f0-9]{12})$',(folder/'tasks.txt').read_text(),re.M)
    rows=(folder/'answers.txt').read_text().splitlines()
    if not keys or len(keys)!=len(set(keys)) or len(rows)!=len(keys):raise ValueError('number of results')
    result={}
    for i,(tag,line) in enumerate(zip(keys,rows),1):
        k,x,y,z=[v.strip() for v in line.split('|')]
        good=(x in ('y','n') and y in ('y','n') and len(z)>=16) if review else (
            x in ('y','n','u') and len(y)>=16 and (len(z)>=18 if x=='u' else z=='-'))
        if k!=tag or not good:raise ValueError('row '+str(i))
        result[k]=(x,y,z)
    return result
if __name__=='__main__':print('Completed',len(parse(Path.cwd())))
