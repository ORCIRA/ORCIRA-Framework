"""Conservative registry linkage. No organization names or event dates in output."""
import csv
import json
import hashlib
import re
import sys
import unicodedata
from collections import Counter,defaultdict
from datetime import date,datetime
from pathlib import Path
from guide_frame import digest,require,HERE

PINS={'ca.csv':'f5f9a884e90d7b1ae4fca145c7007b3047cb2d35dccb1b0b73f2dd4f5a4f89e1',
      'wa.json':'562a076077cdb0a363c7ff1f2fcc013df3c31b10c83068a1fe03a9632c9b360c'}
CUTOFF=date(2026,12,15)


def norm(value):
    words=re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',value).casefold())
    while words and words[-1] in {'inc','incorporated','corporation','corp','llc','ltd','limited','plc','llp'}:
        words.pop()
    return ' '.join(words)


def parse(value):
    if not value:
        return None
    try:
        return datetime.strptime(value,'%m/%d/%Y').date() if '/' in value else date.fromisoformat(value[:10])
    except ValueError:
        return None


def clusters(rows):
    # Rows carry normalized organization and event dates. Connected components include transitive overlap.
    parent=list(range(len(rows)))
    def root(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    seen={}
    for i,(_,_,name,days) in enumerate(rows):
        for key in [('organization',name)]+[('boundary',d) for d in sorted(days)]:
            other=seen.setdefault(key,i)
            parent[root(i)]=root(other)
    components=defaultdict(list)
    for i,row in enumerate(rows):
        components[root(i)].append(row)
    return list(components.values())


def order(row):
    return hashlib.sha256(f'ORCIRA-Q3K-CAWA-1|{row[0]}|{row[1]}'.encode()).hexdigest()


def link(california,washington):
    lookup=defaultdict(set)
    ca={}
    counts=Counter()
    for i,(name,times,reported) in enumerate(california,1):
        days=set(map(parse,map(str.strip,times.split(','))))
        org=norm(name)
        stamp=parse(reported)
        if not org or None in days or not stamp or max(days)>CUTOFF or stamp>CUTOFF or min(days)>stamp:
            counts['ca_incomplete_or_invalid']+=1
            continue
        ca[i]=(org,days,stamp)
        for day in days:
            lookup[org,day].add(i)
    proposals=[]
    for i,row in enumerate(washington,1):
        if row['databreachcause'] not in ('Cyberattack','Unauthorized Access'):
            counts['wa_other']+=1
            continue
        start,end,reported=(parse(row.get(k)) for k in ('datestart','dateend','datesubmitted'))
        org=norm(row.get('name',''))
        if not org or None in (start,end,reported) or not start<=end<=CUTOFF or not start<=reported<=CUTOFF:
            counts['wa_incomplete_or_invalid']+=1
            continue
        candidates=lookup[org,start]|lookup[org,end]
        accepted=[j for j in sorted(candidates) if abs((reported-ca[j][2]).days)<=90]
        if not accepted:
            counts['wa_unmatched']+=1
        for j in accepted:
            proposals.append((j,i,org,ca[j][1]|{start,end}))
    ac=Counter(r[0] for r in proposals)
    aw=Counter(r[1] for r in proposals)
    unique=[r for r in proposals if ac[r[0]]==1 and aw[r[1]]==1]
    groups=clusters(unique)
    sample=sorted((min(group,key=order) for group in groups),key=order)
    return {**counts,'ca_total':len(california),'wa_total':len(washington),
        'proposed_pairs':len(proposals),'matched_wa_rows':len(aw),'unique_pairs':len(unique),
        'one_per_organization':len({r[2] for r in unique}),'components':len(groups),
        'largest_component':max(map(len,groups),default=0),'multiple_pairs_in_component':sum(len(g)>1 for g in groups),
        'queue':[order(row) for row in sample[:100]],'qualified':0},sample


def screen(source,dest):
    for f,d in PINS.items():
        require(digest(source/f)==d,'Unexpected source edition '+f)
    require((HERE/'sources.sha256').read_text().split()[0]==digest(HERE/'SOURCE-PLAN.md'),'Changed preregistration')
    with (source/'ca.csv').open(encoding='utf-8-sig',newline='') as f:
        c=list(csv.reader(f))[1:]
    w=json.loads((source/'wa.json').read_text())
    require(len(set(row['id'] for row in w))==len(w),'Duplicate Washington identifier')
    result,selection=link(c,w)
    result.update(source_digests=PINS,registration=digest(HERE/'SOURCE-PLAN.md'))
    (dest/'intake.json').write_text(json.dumps(result,indent=2)+'\n')
    # Preserve restricted local row lookup separately from the shareable output.
    with (source/'review-map.csv').open('x',newline='') as f:
        x=csv.writer(f)
        x.writerow(['commitment','CA_record','WA_record'])
        for row in selection[:100]:
            x.writerow([order(row),row[0],row[1]])
    print({**result,'queue':len(result['queue'])})


if __name__=='__main__':
    screen(Path(sys.argv[1]),Path(sys.argv[2]))
