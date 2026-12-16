"""Aggregate matching, not confirmation. No remote calls or article text in the output."""
from registry import *
from collections import defaultdict,Counter
from datetime import date

def load_tables(src):
    rows={}
    for key,h,md5 in [('global','a88ae18a312d2877e70c37856c41e06096f93a13f1e9a306b4fae9eb1ad5c7ce','46d5006f6211d15c87fccb5a38b66626'),
                      ('receiver','1f1bcea92eaef8c842afbf7bf2408e7222526dc1d41af66c5a8e26c2feaedb78','9368db87b618c3b70a245302b3c66d97')]:
        path=src/(key+'.csv')
        require(digest(path)==h and hashlib.md5(path.read_bytes()).hexdigest()==md5,'changed edition')
        with path.open(newline='') as f:
            rows[key]=list(csv.DictReader(f))
    require(len(rows['global'])==len({r['incident_id'] for r in rows['global']})==3414,'global table')
    require(len(rows['receiver'])==12180,'receiver table')
    return rows['global'],rows['receiver']

def parsed(s):
    if not re.fullmatch(r'[0-9]{2}\.[0-9]{2}\.[0-9]{4}',s):
        return None
    return day('-'.join(reversed(s.split('.'))))

def getrefs(urls,suffix):
    ids,hosts=set(),set()
    for link in urls:
        ref=reference(link.strip())
        if ref and suffix.domain(ref[0]):
            ids.add(ref[1])
            hosts.add(suffix.domain(ref[0]))
    return ids,hosts

def corpus(archive,suffix):
    names=Components()
    events=Components()
    incident={}
    with tarfile.open(archive,'r|gz') as tar:
        for m in tar:
            path=m.name.split('/')
            if len(path)<3 or path[1] not in ['organizations','records'] or not m.isfile() or not m.name.endswith('.json'):
                continue
            require(path[0].endswith(REV) and m.size<5000000,'unexpected file')
            r=json.load(tar.extractfile(m))
            if path[1]=='organizations':
                aliases(names,r)
                continue
            row=process(r,events,names,suffix,set())
            if row['published'] and row['confirmed']:
                i=r['id']
                row['when']=day(r.get('occurredOn'))
                row['hostset']=getrefs(r['references'],suffix)[1]
                row['victim']='name:'+normalize(r['victim'].get('name'))
                incident[i]=row
    require(len(incident)==19024,'previous frame changed')
    for r in incident.values():
        r['orgs']={names.root(k) for k in r['orgs']}
    return names,incident

def evaluate(src,previous,earlier):
    require(digest(src/'archive.tar.gz')==SHA and digest(src/'suffix.dat')==PSL,'wrong reference inputs')
    suffix=Suffix((src/'suffix.dat').read_text().splitlines())
    global_rows,receivers=load_tables(src)
    organizations,records=corpus(src/'archive.tar.gz',suffix)
    first=earlier/'restricted.json'
    originals=json.loads(first.read_bytes())
    require(pin(originals)==json.loads((earlier/'report.json').read_bytes())['primary_register'],'primary frame drift')
    primary={row['reference'] for row in originals}
    all_primary=primary|{i for v in originals for i in v['related']}
    previous_names={organizations.root('name:'+k) for k in previous[0]}
    previous_refs=previous[1]
    by_alias,by_name,by_url=defaultdict(set),defaultdict(set),defaultdict(set)
    for i,r in records.items():
        for k in r['orgs']:
            by_alias[k].add(i)
        by_name[r['victim']].add(i)
        for ref in r['refs']:
            by_url[ref].add(i)
    rec=defaultdict(set)
    for r in receivers:
        name=normalize(r['name'])
        if name:
            rec[r['incident_id']].add('name:'+name)
    counts=Counter(global_records=len(global_rows),receiver_rows=len(receivers),
        distinct_incidents_with_receiver_rows=len({r['incident_id'] for r in receivers}))
    eligible={}
    matched=defaultdict(set)
    reverse=defaultdict(set)
    observations=[]
    for item in global_rows:
        i=item['incident_id']
        raw=rec[i]
        keys={organizations.root(k) for k in raw}
        start,end=parsed(item['start_date']),parsed(item['end_date'])
        attribution=[v for v in map(parsed,re.findall(r'\b\d{2}\.\d{2}\.\d{4}\b',item['attribution_date'])) if v]
        urls,domains=getrefs(item['source_url'].split(';'),suffix)
        exact_name=set().union(*(by_name[k] for k in raw))
        any_name=set().union(*(by_alias[k] for k in keys))
        same_reference=set().union(*(by_url[k] for k in urls))
        year={k for k in any_name if start and records[k]['when'] and records[k]['when'].year==start.year}
        exact={k for k in year if records[k]['when']==start}
        for label,hit in [('exact_or_alias_name',any_name),('raw_name',exact_name),
                     ('same_year',year),('same_day',exact),('same_day_literal_name',exact&exact_name),
                     ('same_reference',same_reference),('same_day_in_primary',exact&primary),
                     ('any_citation_in_primary',same_reference&all_primary)]:
            counts[label]+=bool(hit)
        counts['pairs_same_day']+=len(exact)
        for k in exact:
            current=records[k]
            matched[i].add(k)
            reverse[k].add(i)
            observations.append(dict(eu=i,other=k,primary=k in primary,
                common_reference=bool(current['refs']&urls),common_host=bool(current['hostset']&domains),
                each_unique_host=bool(current['hostset']-domains and domains-current['hostset'])))
        if not keys:continue
        counts['with_named_receiver']+=1
        if not start:continue
        counts['with_start']+=1
        if end and end<start:
            counts['negative_time']+=1
            continue
        if not ((end and end>start) or any(t>start for t in attribution)):continue
        counts['with_later_day']+=1
        if len(domains)<2:continue
        counts['with_two_domains']+=1
        if keys&previous_names or urls&previous_refs:continue
        counts['without_earlier_panel_match']+=1
        if any_name or same_reference:continue
        counts['without_any_first_inventory_match']+=1
        eligible[i]=dict(orgs=keys,refs=urls,event=i)
    one_pair=[v for v in observations if len(matched[v['eu']])==len(reverse[v['other']])==1]
    counts['one_to_one_exact_pairs']=len(one_pair)
    for k in ('common_reference','common_host','each_unique_host','primary'):
        counts['one_to_one_'+k]=sum(v[k] for v in one_pair)
    counts['one_to_one_primary_each_unique_host']=sum(v['primary'] and v['each_unique_host'] for v in one_pair)
    for v in observations:
        v['credit']=0
    components=pool(eligible)
    counts['by_organization_only']=len(pool(eligible,'org'))
    counts['by_organization_and_citation']=len(components)
    hold=[dict(code=order(g[0]),reference=g[0],related=g[1:],credit=0) for g in components]
    private=dict(links=observations,secondary=hold)
    return dict(counts=dict(counts),provider='EuRepoC 1.3.2',commitment=pin(private),credit=0),private

def main(src,index,vcdb,first,earlier,out):
    os.umask(0o077)
    for file in ['screen.sha256','secondary.sha256']:
        for line in (HERE/file).read_text().splitlines():
            h,f=line.split('  ')
            require(digest(HERE/f)==h,'changed source method')
    r,data=evaluate(src,prior(index,vcdb,first),earlier)
    out.mkdir()
    write(out/'corroboration.json',r)
    write(out/'private-links.json',data)
    print(r['counts'])

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
