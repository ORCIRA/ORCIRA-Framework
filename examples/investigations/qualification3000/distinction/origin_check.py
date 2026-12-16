from pathlib import Path
import sys,re,json

def load(p):
    return json.loads((p/'records.json').read_bytes())

def check(p):
    rows=(p/'decisions.txt').read_text().splitlines()
    expected=re.findall('^## (T[0-9]{3})$',(p/'new.txt').read_text(),re.M)
    if len(rows)!=len(expected) or len(rows)!=40:raise ValueError('number of decisions')
    valid=set(load(p))
    result={}
    for n,(key,line) in enumerate(zip(expected,rows),1):
        tag,rating,refs,note=[s.strip() for s in line.split('|')]
        ids=refs.split(',') if refs!='-' else []
        if (key!=tag or rating not in ('distinct','template','event','uncertain') or len(note)<14
            or not set(ids)<=valid-{key} or len(set(ids))!=len(ids) or rating=='distinct' and ids or
            not ids and rating in ('template','event')):raise ValueError('rating '+str(n))
        result[key]=[rating,ids]
    return result

if __name__=='__main__':
    if len(sys.argv)>1:
        values=load(Path.cwd())
        for k in sys.argv[1:]:print(k,values[k])
    else:
        a=check(Path.cwd())
        print(len(a),'decisions',sum(r[0]!='distinct' for r in a.values()),'concerns')
