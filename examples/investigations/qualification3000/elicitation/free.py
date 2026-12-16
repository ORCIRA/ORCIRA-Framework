from pathlib import Path
def plans(d):
    ids=[r.split(' | ')[0] for r in (d/'alerts.txt').read_text().splitlines()]
    rows=[line.split('|') for line in (d/'plans.txt').read_text().splitlines() if line]
    if [r[0] for r in rows]!=ids or len(ids)!=len(set(ids)): raise ValueError('order or count')
    result={}
    for i,*fields in rows:
        parts=[q.strip() for q in fields]
        if not fields or len(set(parts))!=len(parts) or (parts!=['-'] and any(len(q)<6 or not q.endswith('?') for q in parts)):
            raise ValueError('question '+i)
        result[i]=[] if parts==['-'] else parts
    return result
if __name__=='__main__':
    a=plans(Path.cwd())
    print(len(a),'alerts',sum(map(len,a.values())),'questions')
