"""Independent calendar arithmetic for each controlled manifest pair."""
from datetime import datetime,timezone,timedelta
from hashlib import sha256
from pathlib import Path
import json,sys
from collections import Counter,defaultdict

def need(v):
    if not v:raise ValueError('calendar check')
def verify(folder):
    raw=(folder/'../../v12/shared/core.definition.json').read_bytes()
    graph=json.loads(raw)
    result=json.loads((folder/'data/intervals.json').read_bytes())
    need(sha256(raw).hexdigest()==result['digest'])
    basis=datetime(2024,2,29,23,45,tzinfo=timezone.utc)
    expected=[basis,basis+timedelta(minutes=30)]
    counts=defaultdict(Counter)
    zones=result['zones']
    need([datetime.fromisoformat(result['win'][k]) for k in ('start','end')]==expected)
    need(set(zones)=={'zero','previous','half','start','finish','precision','digits','uncertain'})
    trace=[]
    for q in graph['questions']:
        fields=sorted(set(q['parameters'])-{'window'})
        rows=['repeat','shuffle','event']+(['subject'] if fields else [])+list(zones)
        for name in rows:
            if name in zones:
                zone=zones[name]
                stamps=[zone[k] for k in ('start','end')]
                moments=[datetime.fromisoformat(t).astimezone(timezone.utc) for t in stamps]
                same=moments==expected
                eligible=all('.' not in x and not x.endswith('-00:00') for x in stamps) and 'precision' not in zone
                possible=int(same and eligible)
                size=1+int(zone!=result['win'])
            else:
                size=1+int(name in ('event','subject'))
                possible=0
            counts[name].update(examples=1,two=size-1,hinted=possible)
            trace.append([q['id'],name,size,possible])
    need(result['questions']==len(graph['questions'])==532)
    need(len(trace)==result['checks'] and dict(counts)==result['group'] and not result['misses'])
    need(sha256(json.dumps(trace,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==result['trace'])
    need(len(result['counts'])==6 and all(v['tested']==v['passed']==len(trace) for v in result['counts'].values()))
    print('independent calendar checks',len(trace),sum(v['hinted'] for v in counts.values()),'candidates')
if __name__=='__main__':verify(Path(__file__).resolve().parent)
