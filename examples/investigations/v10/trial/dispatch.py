"""Blind reader assignment and decoding. Do not put source IDs for expected transitions into the packets."""
from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
import csv,json,sys,shutil
D=Path(__file__).resolve().parent
NINE=D.parent.parent/'v9/shared/core.definition.json'
PIN='d1a4a9c456cf8d101e1acef856345e8eaac430d5668b54c5c4bcc29986766372'
assert sha256(NINE.read_bytes()).hexdigest()==PIN
G=json.loads(NINE.read_bytes())
short=lambda k:k.rsplit(':',1)[-1]
Q={short(q['id']):q for q in G['questions']}
E={short(e['id']):e for e in G['transitions']}
def digest(k):return sha256(('replication-01/'+k).encode()).hexdigest()
with (D/'backlog.csv').open() as fd: backlog={e['id']:e for e in csv.DictReader(fd)}
P1={k:e for k,e in backlog.items() if e['priority']=='1'}
assert len(P1)==236 and len(backlog)==1042 and set(backlog)<=E.keys()
def source():
    records={}
    for i in range(1,9):
        data=json.loads((D/'source'/f'A{i}.json').read_bytes())
        for p in data:
            k=p['id']
            assert k in P1 and k not in records,k
            for f in ('before','lead','yes','no','unknown','decoy','finding','recommend'):
                assert isinstance(p[f],str) and p[f].strip(),(f,k)
            assert p['recommend'] in ('keep','merge','retire','narrow'),k
            assert len({p[a] for a in ['yes','no','unknown','decoy']})==4
            records[k]=p
    assert records.keys()==P1.keys()
    return records
def panels():
    # Four different readers per lead. No reader receives two variants of one lead.
    records=source()
    out=defaultdict(list)
    for i,k in enumerate(sorted(records,key=digest)):
        p=records[k]
        modes=sorted(['yes','no','unknown','decoy'],key=lambda v:digest(k+'-'+v))
        for j,mode in enumerate(modes):
            r=1+(4*i+j)%8
            e=P1[k]
            more=p[mode] if mode=='decoy' else p['lead']+' '+p[mode]
            out[r].append((k,mode,e['source'],p['before'],more))
    for r,items in out.items():
        items.sort(key=lambda row:digest(row[1]+row[0]))
        assert len(items)==len({v[0]for v in items})==118
    return out
def distribute(folder):
    for i,items in panels().items():
        p=folder/f'R{i}'
        p.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(D/'task.txt',p/'task.txt')
        shutil.copyfile(NINE,p/'graph.json')
        clean=lambda t:' '.join(t.split())
        (p/'records.tsv').write_text(''.join(f'{n}\t{s}\t{clean(a)}\t{clean(b)}\n' for n,(_,_,s,a,b) in enumerate(items,1)))
        sources={x[2] for x in items}
        rules=defaultdict(list)
        for e in E.values():
            k=short(e['sourceQuestionId'])
            if k not in sources:continue
            rules[k,e['guardOutcome'][0]].append(short(e['targetQuestionId']))
        ids=sources.union(*(set(v) for v in rules.values()))
        (p/'routes.txt').write_text(''.join(f'{s} {a} '+ ' '.join(sorted(t))+'\n' for (s,a),t in sorted(rules.items())))
        (p/'index.tsv').write_text(''.join(f"{q}\t{Q[q]['prompt']}\t{Q[q]['metadata']['usage']}\n"for q in sorted(ids)))
def pack_open(out,graph):
    raw=json.loads((D/'open/packets.json').read_bytes())
    for n,pkt in enumerate(raw,1):
        dest=out/f'W{n}'
        dest.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(D/'open/task.txt',dest/'task.txt')
        shutil.copyfile(graph,dest/'graph.json')
        (dest/'packet.json').write_text(json.dumps(pkt,ensure_ascii=False,indent=2))
if __name__=='__main__':
    if '--open' in sys.argv:pack_open(Path(sys.argv[1]),Path(sys.argv[3]) if len(sys.argv)>3 else NINE)
    else:distribute(Path(sys.argv[1]))
