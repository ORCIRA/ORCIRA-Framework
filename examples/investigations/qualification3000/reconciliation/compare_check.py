import json,sys,re
from pathlib import Path

def parse(p):
    ids=re.findall(r'^Block ([0-9a-f]{10}) ',(p/'anchors.txt').read_text(),re.M)
    lines=(p/'decisions.txt').read_text().splitlines()
    out={}
    for pos,(expected,line) in enumerate(zip(ids,lines,strict=True),1):
        key,flags,basis=map(str.strip,line.split('|'))
        values=[] if flags=='-' else flags.split(',')
        if (key!=expected or key in out or len(values)!=len({v[0] for v in values if v}) or
                not all(re.fullmatch(r'[1-9][etu]',v) for v in values) or
                (len(basis)<14 if values else basis!='-')):
            raise ValueError('block number '+str(pos))
        out[key]={int(v[0]):v[1] for v in values}
    if not ids:raise ValueError('no assignments')
    return out
if __name__=='__main__':
    if len(sys.argv)>1:
        bank=json.loads(Path('records.json').read_bytes())
        for v in sys.argv[1:]:print(v,bank[v])
    else:
        d=parse(Path.cwd())
        print('blocks',len(d),'potential links',sum(map(len,d.values())))
