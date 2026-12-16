"""Split responses by packet and strip navigation details before scoring."""
from pathlib import Path
import json,hashlib,sys
home=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
hashcode=lambda s:hashlib.sha256(s.encode()).hexdigest()

def make(source,out):
    hidden={}
    for idx in range(1,6):
        batch=out/str(idx)
        batch.mkdir(exist_ok=True,parents=True)
        for name in ['evidence','key']:
            (batch/(name+'.json')).write_text(json.dumps(read(home/'inputs'/(name+'.json'))[(idx-1)*2:idx*2],ensure_ascii=False,indent=2)+'\n')
        data=[]
        for num in [idx*2-1,idx*2]:
            cid=f'N{num:02}'
            for name in 'ABCDEFGH':
                case=next(x for x in read(source/(name+'.json')) if x['id']==cid)
                anon=hashcode('orcira-review-'+cid+name)[:8]
                hidden[anon]=(cid,name)
                trim=lambda x:{k:x[k] for k in ('claim','a','refs')}
                data.append(dict(token=anon,id=cid,steps=list(map(trim,case['steps'])),findings=list(map(trim,case['findings']))))
        data.sort(key=lambda r:(r['id'],r['token']))
        (batch/'answers.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    assert len(hidden)==80
    (out/'lookup.json').write_text(json.dumps(hidden,indent=2)+'\n')
    return hidden

if __name__=='__main__':make(*map(Path,sys.argv[1:]))
