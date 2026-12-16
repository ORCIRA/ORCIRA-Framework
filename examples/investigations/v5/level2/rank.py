"""Aggregate the public VCDB snapshot offline. Never emit raw records or identifiers."""
from collections import Counter,defaultdict
from hashlib import sha256
import json, sys, tarfile

REV='2c5d47e91c646725835bc9f7bec5b810627561ad'
CLASSES={'error','social','misuse','hacking','malware'}
NON_SPECIFIC={'other','unknown','na','n/a','not applicable','none'}

def extract(r):
    actions=r.get('action',{})
    terms=set()
    for category in CLASSES:
        for value in actions.get(category,{}).get('variety',[]):
            if value.strip().casefold() not in NON_SPECIFIC:
                terms.add(category+'/'+value)
    if {'malware/Backdoor','malware/C2'} & terms:
        terms.discard('malware/Backdoor or C2')
    # Pure loss, mishandling or human error requires a digital context.
    if not any(k in actions for k in ('malware','hacking','social')):
        assets=[a.get('variety','') for a in r.get('asset',{}).get('assets',[])]
        if not any(a.startswith(('U - ','S - ','N - ','T - ','E - ')) or
                   a in ('M - Flash drive','M - Disk drive','M - Disk media') for a in assets):
            return ()
    return tuple(sorted(terms))

def census(archive):
    bins=defaultdict(list)
    tally=Counter()
    source=sha256()
    with tarfile.open(archive) as records:
        for member in records:
            path=member.name.split('/')
            if len(path)<5 or path[1:4]!=['data','json','validated'] or not member.isfile() or not member.name.lower().endswith('.json'):
                continue
            if path[0]!='VCDB-'+REV: raise ValueError('Unexpected source version')
            raw=records.extractfile(member).read()
            source.update(member.name.encode()+b'\0'+sha256(raw).digest())
            r=json.loads(raw)
            tally['files']+=1
            key=r['incident_id'].strip().lower()
            if not key: raise ValueError('Empty incident ID')
            status=r.get('plus',{}).get('analysis_status')
            year=int(r['timeline']['incident']['year'])
            bins[key].append((r.get('security_incident')=='Confirmed' and status!='Ineligible', extract(r),year))
    tally['ids']=len(bins)
    c=Counter()
    years=Counter()
    distribution=defaultdict(Counter)
    for vals in bins.values():
        if len(vals)>1:
            tally['repeatedIdsExcluded']+=1
            continue
        ok,pattern,year=vals[0]
        if not ok:
            tally['statusExcluded']+=1
        elif not pattern:
            tally['outOfScopeOrUnspecified']+=1
        else:
            c[pattern]+=1
            years[year]+=1
            distribution[pattern][year]+=1
    order=sorted(c.items(),key=lambda x:(-x[1],x[0]))
    assert len(order)>=100
    rows=[dict(rank=i,actions=list(k),count=n,years=dict(sorted(distribution[k].items()))) for i,(k,n) in enumerate(order,1)]
    cutoff=order[99][1]
    return dict(source='https://github.com/vz-risk/VCDB/tree/'+REV, revision=REV,
        attribution='VERIS Community Database contributors. Adapted counts under CC BY-SA 4.0.',
        license='https://creativecommons.org/licenses/by-sa/4.0/', validatedDigest=source.hexdigest(),
        counts=dict(tally),byYear=dict(sorted(years.items())),eligible=sum(c.values()),patterns=len(c),
        top100=sum(x['count'] for x in rows[:100]),cutoff=cutoff,
        tiesAtCutoff=sum(n==cutoff for k,n in order),aboveCutoff=sum(n>cutoff for k,n in order),ranking=rows)
if __name__=='__main__':
    print(json.dumps(census(sys.argv[1]),indent=2))
