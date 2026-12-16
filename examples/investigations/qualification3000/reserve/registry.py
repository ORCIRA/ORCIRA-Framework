"""Offline metadata linkage. No network or report rendering. Never extract archive paths."""
import csv,datetime,hashlib,ipaddress,json,os,re,sys,tarfile
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from shortlist import norm,PINS
from guide_frame import require,digest

REV='d7d26bfc189a3492539e2e078040243487738d2b'
SHA='42709dc34d732b2a3ea136acb96f1059371a1e92070e20d446561ee62f41b6ca'
PSL='be3c5efd9195a1085de3e1520363d0bce8908752a69790d561fd90a7833f78c6'
VC='664b069cf5260207cef0acc4a0dca5f415c3bae9354b8b3c46529802f8e91147'
FIRST='ee012e084d145d9fd67933a31aa9a8280a02ebc0696dd978d523daca9880757d'
CUTOFF=datetime.date(2026,12,14)
def hashval(v):
    return hashlib.sha256(v.encode()).hexdigest()

def pin(x):
    return hashval(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')))

def write(path,x):
    with path.open('x') as f:
        json.dump(x,f,indent=2,sort_keys=True)
        f.write('\n')

def day(v):
    if not isinstance(v,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',v):
        return None
    try:
        value=datetime.date.fromisoformat(v)
    except ValueError:
        return None
    return value if value<=CUTOFF else None

def normalize(x):
    if not isinstance(x,str):
        return ''
    s=norm(x)
    if s in ('unknown','unidentified','undisclosed','none','n a','na','other','not disclosed','anonymous','redacted','various','multiple'):
        return ''
    return s

class Components:
    def __init__(self):
        self.parent={}
        self.n={}
    def root(self,x):
        if x not in self.parent:
            self.parent[x]=x
            self.n[x]=1
        p=self.parent
        while p[x]!=x:
            p[x]=p[p[x]]
            x=p[x]
        return x
    def union(self,k,*others):
        head=self.root(k)
        for v in others:
            a=self.root(v)
            if head==a:
                continue
            if self.n[head]<self.n[a]:
                a,head=head,a
            self.parent[a]=head
            self.n[head]+=self.n[a]
        return head

def reference(value):
    # Only archive citation metadata is compared. Do not resolve or contact any URL.
    if not isinstance(value,str):
        return None
    try:
        p=urlsplit(value.strip())
        if p.scheme not in ('http','https') or not p.hostname or p.username or p.password:
            return None
        host=p.hostname.strip('.').lower().encode('idna').decode()
        try:
            ipaddress.ip_address(host)
            return None
        except ValueError:
            pass
        if '.' not in host or not all(re.fullmatch('[a-z0-9-]+',v) for v in host.split('.')):
            return None
        if host.startswith('www.'):
            host=host[4:]
        path=p.path.rstrip('/')
        if not path and not p.query:
            return None
        # Omit tracking parameters and fragments. Err toward joining citing reports.
        return host,hashval(host+path)
    except (ValueError,UnicodeError):
        return None

class Suffix:
    def __init__(self,lines):
        self.exact,self.star,self.exceptions=set(),set(),set()
        for v in lines:
            v=v.split('//')[0].strip()
            if not v:
                continue
            group=self.star if v.startswith('*.') else self.exceptions if v.startswith('!') else self.exact
            group.add(v.removeprefix('*.').removeprefix('!').encode('idna').decode().lower())
    @lru_cache(maxsize=65536)
    def domain(self,host):
        parts=host.split('.')
        start=len(parts)-1
        for i in range(len(parts)):
            frag='.'.join(parts[i:])
            if frag in self.exceptions:
                start=i+1
                break
            if frag in self.star and i>0:
                start=i-1
                break
            if frag in self.exact:
                start=i
                break
        if start<1:
            return None
        return '.'.join(parts[start-1:])

def prior(index,veris,first):
    for k,h in PINS.items():
        require(digest(index/k)==h,'wrong register')
    groups=defaultdict(set)
    with (index/'ca.csv').open(encoding='utf-8-sig',newline='') as f:
        for v in list(csv.reader(f))[1:]:
            groups[normalize(v[0])].add('CA')
    for v in json.loads((index/'wa.json').read_bytes()):
        groups[normalize(v.get('name'))].add('WA')
    require(pin(json.loads((first/'stage-100.canonical.json').read_bytes()))==FIRST,'changed first-stage archive')
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location('authorcheck',HERE.parent/'enrollment/check.py')
    checker=module_from_spec(spec)
    spec.loader.exec_module(checker)
    n=0
    for f in sorted((first/'authored').glob('*.txt')):
        for v in checker.parse(f):
            groups[normalize(v['org'])].add('SIM')
            n+=1
    require(n==120,'unexpected proposal count')
    sources=set()
    h=hashlib.sha256()
    with tarfile.open(veris,'r|gz') as tar:
        for m in tar:
            if m.name.split('/')[1:4]!=['data','json','validated'] or not m.isfile() or not m.name.lower().endswith('.json'):
                continue
            require(m.size<5000000,'record size')
            raw=tar.extractfile(m).read()
            h.update(m.name.encode()+b'\0'+hashlib.sha256(raw).digest())
            r=json.loads(raw)
            groups[normalize((r.get('victim') or {}).get('victim_id'))].add('VCDB')
            for u in re.findall(r'https?://[^\s,;\]"<>]+',str(r.get('reference',''))):
                ref=reference(u)
                if ref:
                    sources.add(ref[1])
    require(h.hexdigest()==VC,'changed prior source')
    groups.pop('',None)
    return groups,sources

def aliases(orgs,r):
    i='org:'+r['id']
    names=[r.get('name'),r.get('legalName'),*r.get('aliases',[]),*[v['name'] for v in r.get('names',[])]]
    orgs.union(i,*['name:'+q for q in map(normalize,names) if q])
    if r.get('mergedInto'):
        orgs.union(i,'org:'+r['mergedInto'])
    for rel in r.get('relations',[]):
        orgs.union(i,'org:'+rel['to'])

def process(r,events,orgs,suffix,prior_urls):
    i=r['id']
    bridge=[]
    if r.get('mergedInto'):
        bridge.append(r['mergedInto'])
    if r.get('eventKey'):
        bridge.append('event:'+r['eventKey'])
    bridge += [v['to'] for v in r.get('links',[])]
    orgids=set()
    main=set()
    for p in r.get('parties',[]):
        if p['role']=='campaign' and p.get('ref'):
            bridge.append('campaign:'+p['ref'])
        if p['role'] in ('victim','affected','third-party'):
            links=[]
            if p.get('ref'):
                links.append('org:'+p['ref'])
            name=normalize(p.get('name'))
            if name:
                links.append('name:'+name)
            if links:
                orgs.union(*links)
                orgids.update(links)
                if p['role']=='victim':
                    main.update(links)
    v=normalize(r['victim'].get('name'))
    if v:
        main.add('name:'+v)
        orgids.add('name:'+v)
    if main:
        orgs.union(*sorted(main))
    events.union(i,*bridge)
    refs=set()
    domains=set()
    for u in r['references']:
        data=reference(u)
        if data:
            host,h=data
            domain=suffix.domain(host)
            if domain:
                domains.add(domain)
                refs.add(h)
    text=r['texts'].get('en') or {}
    dates={day(v.get('date')) for v in text.get('timeline',[]) if str(v.get('event') or '').strip()}
    dates.discard(None)
    status=r.get('state')
    confirmed=r['classification'].get('confidence')=='confirmed'
    dates_ok=day(r.get('disclosedOn')) and all(day(r[k]) for k in ('occurredOn','confirmedOn') if r.get(k))
    return dict(published=status=='published',confirmed=confirmed,dates_ok=bool(dates_ok),
        orgs=orgids,principal=bool(v and main),refs=refs,hosts=len(domains),days=len(dates),
        body=bool(str(text.get('body') or '').strip()),timeline=bool(text.get('timeline')),
        earlier_ref=bool(prior_urls&refs))

def snapshot(archive,psl,previous):
    require(digest(archive)==SHA and digest(psl)==PSL,'wrong source version')
    suffix=Suffix(psl.read_text().splitlines())
    events,orgs=Components(),Components()
    records={}
    with tarfile.open(archive,'r|gz') as t:
        for m in t:
            path=m.name.split('/')
            if len(path)<3 or path[1] not in ('organizations','records') or not m.isfile() or not m.name.endswith('.json'):
                continue
            require(path[0].endswith('-'+REV) and m.size<5000000,'invalid file')
            raw=t.extractfile(m).read()
            r=json.loads(raw)
            if path[1]=='organizations':
                aliases(orgs,r)
            else:
                i=r['id']
                require(i not in records and path[-1]==i+'.json','record ID collision')
                records[i]=process(r,events,orgs,suffix,previous[1])
                records[i]['source_digest']=hashlib.sha256(raw).hexdigest()
    require(len(records)==54854,'wrong record set')
    exposure=defaultdict(set)
    for k,providers in previous[0].items():
        exposure[orgs.root('name:'+k)].update(providers)
    touched=defaultdict(set)
    for i,v in records.items():
        v['event']=events.root(i)
        v['orgs']={orgs.root(k) for k in v['orgs']}
        prior=set().union(*(exposure[k] for k in v['orgs']))
        if v['earlier_ref']:
            prior.add('earlier_reference')
        v['earlier']=prior
        touched[v['event']].update(prior)
    for v in records.values():
        v['component_exposure']=touched[v['event']]
    return records

def order(i):
    return hashval('ORCIRA-EXT-01|'+i)

def pool(candidates,mode='all'):
    groups=Components()
    for k,v in candidates.items():
        groups.union(k,'event:'+v['event'])
        if mode in ('all','org'):
            groups.union(k,*('org:'+x for x in sorted(v['orgs'])))
        if mode in ('all','urls'):
            groups.union(k,*('url:'+x for x in sorted(v['refs'])))
    clusters=defaultdict(list)
    for k in sorted(candidates,key=order):
        clusters[groups.root(k)].append(k)
    return sorted(clusters.values(),key=lambda g:order(g[0]))

def screen(records):
    cohort=dict(records)
    flow=dict(archived=len(records),with_timeline=sum(v['timeline'] for v in records.values()),
              with_body=sum(v['body'] for v in records.values()))
    for f in ['published','confirmed','principal','dates_ok']:
        cohort={i:r for i,r in cohort.items() if r[f]}
        flow['after_'+f]=len(cohort)
    flow['prior_flags_nonexclusive']=dict(Counter(f for v in cohort.values() for f in v['component_exposure']))
    flow['direct_prior']=sum(bool(v['earlier']) for v in cohort.values())
    cohort={i:r for i,r in cohort.items() if not r['component_exposure']}
    flow['after_prior']=len(cohort)
    modes={}
    main=[]
    for name,domains,days,body in [('two_references',0,0,False),('two_domains',2,0,False),
            ('dates_only',0,2,False),('primary',2,2,False),('three_domains',3,2,False),
            ('primary_body',2,2,True),('strict',3,2,True)]:
        sample={i:v for i,v in cohort.items() if v['hosts']>=domains and v['days']>=days and (not body or v['body'])
                and (name!='two_references' or len(v['refs'])>=2)}
        counts={m:len(pool(sample,m)) for m in ['events','urls','org']}
        clusters=pool(sample)
        n=len(clusters)
        modes[name]=dict(files=len(sample),**counts,all=n,largest=max(map(len,clusters),default=0),
                         nonsingleton=sum(len(g)>1 for g in clusters),shortfall=max(0,500-n))
        if name=='primary':
            main=clusters
    vault=[]
    for g in main:
        i=g[0]
        vault.append(dict(code=order(i),reference=i,source_digest=records[i]['source_digest'],
            attribution='Incident Details, https://www.incidentdetails.com/en/data, CC BY 4.0. Offline screening only.',
            canonical='https://github.com/Incident-Details/incident-details-data/blob/'+REV+'/records/'+i.split('-')[1]+'/'+i+'.json',
            related=g[1:],key=None,rights='compilation screen only',independence='unresolved',credit=0))
    return dict(source=REV,flow=flow,pools=modes,primary_register=pin(vault),
                usable_evidence_verified=0,holdout_reserved=0,admitted=0),vault

def run(source,index,vcdb,first,out):
    os.umask(0o077)
    for row in (HERE/'screen.sha256').read_text().splitlines():
        h,f=row.split('  ')
        require(digest(HERE/f)==h,'method drift')
    data=snapshot(source/'archive.tar.gz',source/'suffix.dat',prior(index,vcdb,first))
    result,vault=screen(data)
    out.mkdir()
    write(out/'report.json',result)
    write(out/'restricted.json',vault)
    print(result['flow'],result['pools'])

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
