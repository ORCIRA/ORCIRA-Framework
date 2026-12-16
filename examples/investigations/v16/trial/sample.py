"""Select independently of grades, preserving previous receipt chain and whole groups."""
from pathlib import Path
import json,hashlib,sys
HERE=Path(__file__).resolve().parent
C=HERE.parent.parent/'qualification3000'
def read(p):return json.loads(p.read_bytes())
def pin(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(p,obj):
    s=json.dumps(obj,sort_keys=True,indent=2)+'\n'
    if not p.exists():p.write_text(s)
    assert p.read_text()==s
def choose(root):
    prev=root.parent/'core-reliability'
    final=read(prev/'completed.json')
    enrollment=read(C/'reliability/data/enrollment.json')
    assert pin(final)==enrollment['submission'] and len(final['ledger']['attempts'])==100
    status=read(C/'reliability/data/review-status.json')
    omit=set(status['all_holds']+status['unmeasurable_early'])
    groups=[];picked=[];orig={}
    for i,name in enumerate(('archive','disclosure','custody','reliability')):
        folder=root.parent/('core-'+name)
        inputs=read(folder/'packets.json')
        assert pin(inputs)==read(folder/'frozen.json')['packets']
        for j,p in enumerate(inputs):orig[i*25+j+1]=p
        bucket=[]
        for start in range(25*i+1,25*(i+1)+1,5):
            ids=list(range(start,start+5))
            if omit.intersection(ids):continue
            keys=[final['ledger']['applications'][k-1]['event']for k in ids]
            bucket.append((pin(['sixteen',keys]),ids))
        picked.append(min(bucket));groups.extend(bucket)
    picked.append(min(set((k,tuple(g)) for k,g in groups if (k,g)not in picked)))
    ids=[n for k,g in picked for n in g]
    data=[orig[n] for n in ids]
    assert len(set(ids))==25 and sum(bool(r['updates'])for r in data)==5
    receipt=dict(previous=enrollment['submission'],protocol=hashlib.sha256((HERE/'PROTOCOL.md').read_bytes()).hexdigest(),ids=ids,
        registered_credit=0,packets=pin(data),references=sum(len(p['claims'])for p in data),correction_answers=sum(2*len(p['claims'])for p in data if p['updates']))
    save(HERE/'selection.json',receipt)
    return data
if __name__=='__main__':choose(Path(sys.argv[1]))
