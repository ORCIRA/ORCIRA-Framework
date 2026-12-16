from pathlib import Path
import json
from collections import Counter

def supplements(d):
    allowed=json.loads((d/'allowed.json').read_bytes())
    result={}
    for row in (d/'supplement.txt').read_text().splitlines():
        if not row.strip():continue
        k,status,*fields=[v.strip() for v in row.split('|')]
        if k not in allowed or k in result:raise ValueError('invalid id')
        extra=[];reason=None
        if status=='clear':
            if fields!=['-']:raise ValueError(k+' clear')
        elif status=='hold':
            reason,=fields
            if len(reason)<12:raise ValueError(k+' reason')
        elif status=='add':
            if not fields or len(fields)%2:raise ValueError(k+' pairs')
            for ids,text in zip(fields[0::2],fields[1::2]):
                if not ids or len(ids)!=len(set(ids)) or not set(ids)<=set(allowed[k]) or len(text)<10 or text.endswith('?'):
                    raise ValueError(k+' addition')
                extra.append(dict(signals=ids,text=text))
            if len(set(v['text'] for v in extra))!=len(extra):raise ValueError(k+' repeat')
        else:raise ValueError(k+' status')
        result[k]=dict(status=status,reason=reason,extra=extra)
    if list(result)!=list(allowed):raise ValueError('missing rows or order')
    return result
if __name__=='__main__':
    a=supplements(Path.cwd())
    print(Counter(v['status'] for v in a.values()),sum(len(v['extra']) for v in a.values()),'additions')
