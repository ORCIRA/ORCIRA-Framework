"""Two passes over the pinned public GUIDE test CSV. No source identifiers in output."""
import csv
import hashlib
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

FILE_PIN='fdfd7523efd6e3c26bd0290ba6acbcb237196cf923dd56a28e96802035db35a3'
HERE=Path(__file__).resolve().parent


def require(x,message):
    if not x:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def items(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        rows=csv.reader(f)
        h=next(rows)
        require(h[1:4]==['OrgId','IncidentId','AlertId'] and h[12:14]==['EntityType','EvidenceRole'],'Unexpected schema')
        for row in rows:
            require(len(h)==len(row),'Malformed row')
            yield row


def ranking(pair):
    return hashlib.sha256(f'ORCIRA-Q3K-1|{pair[0]}|{pair[1]}'.encode()).digest()


def select(pairs):
    choices={}
    for pair in sorted(pairs,key=ranking):
        choices.setdefault(pair[0],pair)
    return list(choices.values())


def build(path):
    require(digest(path)==FILE_PIN,'Wrong CSV revision')
    universe=Counter()
    row_count=0
    for r in items(path):
        universe[int(r[1]),int(r[2])]+=1
        row_count+=1
    representatives=select(universe)
    index={key:k for k,key in enumerate(representatives[:3000],1)}
    # Check a second representation using SQL to count groups from individual rows.
    db=sqlite3.connect(':memory:')
    db.execute('CREATE TABLE obs (n INTEGER, a INTEGER, impact INTEGER, kind TEXT)')
    groups=defaultdict(lambda:defaultdict(Counter))
    for r in items(path):
        k=index.get((int(r[1]),int(r[2])))
        if k is None:
            continue
        alert=int(r[3])
        kind,role=r[12:14]
        groups[k][alert][kind,role]+=1
        db.execute('INSERT INTO obs VALUES(?,?,?,?)',(k,alert,int(role=='Impacted'),kind))
    sql={k:list(v) for k,*v in db.execute('''SELECT n,COUNT(*),COUNT(DISTINCT a),
      COUNT(DISTINCT CASE WHEN impact=1 THEN a END),COUNT(DISTINCT kind)
      FROM obs GROUP BY n''')}
    db.close()
    require(len(index)==len(groups)==len(sql),'Sample loss')
    sample=[]
    for k,pair in enumerate(representatives[:3000],1):
        # Keep de-identified multiplicities. Do not preserve source alert order or original IDs.
        shapes=sorted(sorted([t,r,count] for (t,r),count in g.items()) for g in groups[k].values())
        require(sql[k][0]==universe[pair],'Row mismatch')
        sample.append(dict(ordinal=k,summary=sql[k],groups=shapes))
    return dict(file_sha256=FILE_PIN,protocol_sha256=digest(HERE/'PROTOCOL.md'),
        total_rows=row_count,scoped_incidents=len(universe),incident_numbers=len({p[1] for p in universe}),
        organizations=len(representatives),sample=sample)


if __name__=='__main__':
    result=build(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x') as f:
        json.dump(result,f,separators=(',',':'))
        f.write('\n')
    print({**result,'sample':len(result['sample'])})
