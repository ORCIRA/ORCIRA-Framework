"""Split responses by packet and strip navigation details before scoring."""
from pathlib import Path
import json,hashlib,sys
home=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
hashcode=lambda s:hashlib.sha256(s.encode()).hexdigest()

def make(source,out):
    followup=source.resolve().parent.name=='holdout'
    src=source.resolve().parent/'inputs'
    size,groups,prefix,names=(3,2,'T','JKLMNP') if followup else (2,6,'P','ABCDEFGH')
    hidden={}
    for idx in range(1,groups+1):
        batch=out/str(idx)
        batch.mkdir(exist_ok=True,parents=True)
        for name in ['evidence','key']:
            (batch/(name+'.json')).write_text(json.dumps(read(src/(name+'.json'))[(idx-1)*size:idx*size],ensure_ascii=False,indent=2)+'\n')
        data=[]
        for num in range((idx-1)*size+1,idx*size+1):
            cid=f'{prefix}{num:02}'
            for name in names:
                case=next(x for x in read(source/(name+'.json')) if x['id']==cid)
                anon=hashcode('orcira82-mask-'+cid+name)[:8]
                hidden[anon]=(cid,name)
                trim=lambda x:{k:x[k] for k in ('claim','a','refs','rows','gap','reopen') if k in x}
                data.append(dict(token=anon,id=cid,steps=list(map(trim,case['steps'])),findings=list(map(trim,case['findings']))))
        data.sort(key=lambda r:(r['id'],r['token']))
        (batch/'answers.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    assert len(hidden)==groups*size*len(names)
    (out/'lookup.json').write_text(json.dumps(hidden,indent=2)+'\n')
    return hidden

if __name__=='__main__':make(*map(Path,sys.argv[1:]))
