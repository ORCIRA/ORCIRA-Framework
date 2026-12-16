"""Fresh crosswalk from private snapshots, or offline recount on flags only."""
import csv
from collections import Counter,defaultdict
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import sys
import tarfile

HERE=Path(__file__).resolve().parents[1]
Q=HERE.parent/'qualification3000'
sys.path.insert(0,str(Q))
from shortlist import norm,link,order,PINS
from guide_frame import digest,require

REV='2c5d47e91c646725835bc9f7bec5b810627561ad'
PIN='664b069cf5260207cef0acc4a0dca5f415c3bae9354b8b3c46529802f8e91147'
intake=json.loads((Q/'data/intake.json').read_bytes())
docs=json.loads((Q/'data/availability.json').read_bytes())
for line in (HERE/'overlap.sha256').read_text().splitlines():
    expected,file=line.split('  ')
    require(digest(HERE/file)==expected,'Inputs changed')

def victim(record):
    s=record.get('victim',{}).get('victim_id')
    name=norm(s) if isinstance(s,str) else ''
    return name if name not in {'unknown','unidentified','undisclosed','none','n a','na','other','not disclosed'} else ''

def compare(folder,archive):
    for k,d in PINS.items():
        require(digest(folder/k)==d,'Wrong registry edition')
    with (folder/'ca.csv').open(encoding='utf-8-sig',newline='') as f:
        ca=list(csv.reader(f))[1:]
    registry=json.loads((folder/'wa.json').read_bytes())
    frame,selection=link(ca,registry)
    require(all(intake[k]==v for k,v in frame.items()),'Index frame changed')
    with (HERE.parent/'qualification11/data/vcdb.csv').open(newline='') as f:
        old={row['source_sha256'] for row in csv.DictReader(f)}
    require(len(old)==2500,'Previous subset changed')
    total=Counter()
    by_name=defaultdict(list)
    h=sha256()
    matched=Counter()
    with tarfile.open(archive,'r|gz') as tar:
        for m in tar:
            if m.name.split('/')[1:4]!=['data','json','validated'] or not m.isfile() or not m.name.lower().endswith('.json'):
                continue
            require(m.name.startswith('VCDB-'+REV+'/') and m.size<5000000,'Unexpected input')
            raw=tar.extractfile(m).read()
            code=sha256(raw)
            h.update(m.name.encode()+b'\0'+code.digest())
            sampled=code.hexdigest() in old
            if sampled:
                matched[code.hexdigest()]+=1
            r=json.loads(raw)
            org=victim(r)
            t=r['timeline']['incident']
            year=int(t['year'])
            try:
                when=date(year,int(t['month']),int(t['day']))
            except (ValueError,TypeError,KeyError):
                when=None
            for group in (['archive','sample'] if sampled else ['archive']):
                total[group]+=1
                total[group+'_blank']+=int(not org)
                total[group+'_undated']+=int(when is None)
            if org:
                by_name[org].append((year,when,sampled))
    require(h.hexdigest()==PIN and matched==Counter({k:1 for k in old}),'Archive or prior subset changed')
    flags=[]
    for row in selection[:100]:
        _,_,name,dates=row
        years={d.year for d in dates}
        flag={'case':order(row)}
        for group in ['archive','sample']:
            candidates=[v for v in by_name[name] if group=='archive' or v[2]]
            flag[group]=len(candidates)
            flag[group+'_year']=sum(y in years for y,d,s in candidates)
            flag[group+'_day']=sum(d in dates for y,d,s in candidates)
        flags.append(flag)
    return dict(archive_digest=PIN,files=dict(total),flags=flags)

def audit(result,out):
    require(result['archive_digest']==PIN,'Wrong flag edition')
    flags=result['flags']
    require(len(flags)==len(docs)==100 and [f['case'] for f in flags]==intake['queue']==[d['case'] for d in docs],'Queue changed')
    for f in flags:
        for group in ['archive','sample']:
            require(0<=f[group+'_day']<=f[group+'_year']<=f[group]<=result['files'][group],'Invalid count')
        for suffix in ['','_year','_day']:
            require(f['sample'+suffix]<=f['archive'+suffix],'Not a subset')
    hits={k:sum(f[k]>0 for f in flags) for k in flags[0] if k!='case'}
    res=dict(validated=result['files'],leads=len(flags),leads_with_match=hits,attachments=dict(Counter(d['status'] for d in docs)),
        rights_review_complete=0,independent_keys=0,admissions=0,qualifying_credit=0)
    with (out/'overlap.csv').open('w',newline='') as target:
        w=csv.writer(target,lineterminator='\n')
        w.writerow(['lead','attachment',*[k for k in flags[0] if k!='case'],'independence','credit'])
        for i,(f,d) in enumerate(zip(flags,docs),1):
            w.writerow([i,d['status'],*[f[k] for k in flags[0] if k!='case'],'possible prior exposure' if f['archive'] else 'unverified',0])
    (out/'overlap.json').write_text(json.dumps(res,indent=2)+'\n')
    print(res)

if __name__=='__main__':
    if len(sys.argv)==4:
        raw=compare(Path(sys.argv[1]),Path(sys.argv[2]))
        with Path(sys.argv[3]).open('x') as f:
            json.dump(raw,f,indent=2)
            f.write('\n')
    elif len(sys.argv)==2:
        audit(json.loads((HERE/'trial/flags.json').read_bytes()),Path(sys.argv[1]))
    else:
        raise SystemExit('Provide the output folder or private-index folder, archive and fresh flag file')
