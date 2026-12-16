from pathlib import Path
from scope_check import check,issues
from collections import Counter
import json
def challenges(d):
    old=json.loads((d/'base.json').read_bytes())
    rows=[[i.strip() for i in s.split('|')] for s in (d/'challenge.txt').read_text().splitlines() if s.strip()]
    check([r[0] for r in rows]==list(old),'assignment order')
    result={}
    for k,status,why,*more in rows:
        check((status=='clear' and why=='-' and not more) or
              (status in ('add','hold') and len(why)>10 and (status=='add')==bool(more)),k+' decision')
        issues(old[k]+more,k)
        result[k]=dict(status=status,reason=why,add=more)
    return result
if __name__=='__main__':
    r=challenges(Path.cwd());print(Counter(v['status'] for v in r.values()),sum(len(v['add']) for v in r.values()))
