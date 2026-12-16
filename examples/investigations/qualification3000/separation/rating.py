from pathlib import Path
import re

def check(folder):
    text = (folder/'accounts.txt').read_text()
    ids = re.findall(r'^## ([a-f0-9]{12})$', text, re.M)
    lines = (folder/'decisions.txt').read_text().splitlines()
    if len(ids)!=len(lines) or not ids or len(ids)!=len(set(ids)):
        raise ValueError('number of lines')
    paired = (folder/'PAIR.md').exists()
    result = {}
    for i,(token,line) in enumerate(zip(ids,lines),1):
        fields = [x.strip() for x in line.split('|')]
        valid = ((len(fields)==3 and fields[1] in ('distinct','template','event','uncertain')) if paired
                 else (len(fields)==4 and fields[1] in list('ABCDEFGHX') and fields[2] in ('certain','unsure')))
        if not valid or fields[0]!=token or len(fields[-1])<12:
            raise ValueError('incorrect rating at line '+str(i))
        result[token]=fields[1:-1]
    return result

if __name__=='__main__':
    result=check(Path.cwd())
    print(len(result),'valid;',sum(v[-1] in ('uncertain','unsure') for v in result.values()),'uncertain')
