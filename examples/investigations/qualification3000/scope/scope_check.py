import json
from pathlib import Path
def check(s,msg):
    if not s: raise ValueError(msg)
def parse_list(x,n,bound,k):
    if n==0:
        check(x=='-',k+' empty')
        return []
    parts=x.split(',')
    check(len(parts)==n,k+' disposition count')
    for p in parts:
        if p in ('o','p','z'):continue
        seq=p.split('+')
        check(len(set(seq))==len(seq) and all(i.isdecimal() and 0<int(i)<=bound for i in seq),k+' index')
    return parts
def issues(q,k):
    check(len(set(v.casefold() for v in q))==len(q) and all(len(v.split())>=3 and '?' not in v for v in q),k+' question form')
def proposals(d):
    counts=json.loads((d/'sizes.json').read_text())
    rows=[[x.strip() for x in line.split('|')] for line in (d/'scope.txt').read_text().splitlines() if line.strip()]
    check(list(counts)==[row[0] for row in rows],'scope order')
    result={}
    for k,a,b,*qs in rows:
        check(len(qs)>=2,k+' minimum scope')
        issues(qs,k)
        result[k]=dict(claims=qs,votes=[parse_list(s,n,len(qs),k) for s,n in zip([a,b],counts[k])])
    return result
if __name__=='__main__':
    r=proposals(Path.cwd())
    print('alerts',len(r),'objectives',sum(len(v['claims']) for v in r.values()))
