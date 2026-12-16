"""Independent breadth-first grouping and cross-provider contamination check."""
from corroboration import *
from collections import Counter
from urllib.parse import urlsplit

def identifiers(records,urls):
    """Use one opaque token per incidence. No references or organization names in the replay."""
    labels={}
    table=[]
    for i,v in sorted(records.items(),key=lambda item:order(item[0])):
        row={}
        for kind,values in [('event',[v['event']]),('org',sorted(v['orgs'])),('ref',sorted(v['refs'])),('with_query',sorted(urls[i]))]:
            row[kind]=[labels.setdefault((kind,k),len(labels)) for k in values]
        table.append(row)
    return table

def connect(data,fields,max_frequency=None):
    incoming=defaultdict(list)
    for idx,row in enumerate(data):
        for field in fields:
            for k in row[field]:
                if max_frequency is not None and field=='ref' and max_frequency[k]>2:
                    continue
                incoming[k].append(idx)
    adjacency=[set() for _ in data]
    for members in incoming.values():
        # A star and a clique have identical undirected components.
        for n in members[1:]:
            adjacency[n].add(members[0])
            adjacency[members[0]].add(n)
    unseen=set(range(len(data)))
    components=[]
    while unseen:
        first=min(unseen)
        unseen.remove(first)
        group={first}
        queue=[first]
        while queue:
            n=queue.pop(0)
            new=adjacency[n]&unseen
            group.update(new)
            queue.extend(new)
            unseen-=new
        components.append(sorted(group))
    return components

def analysis(rows,expected):
    uses=Counter(k for row in rows for k in row['ref'])
    mode={'events':['event'],'urls':['event','ref'],'org':['event','org'],'all':['event','org','ref'],
          'retain_query':['event','org','with_query'],'ignore_high_frequency':['event','org','ref']}
    out={}
    for name,fields in mode.items():
        groups=connect(rows,fields,uses if name=='ignore_high_frequency' else None)
        hist=Counter(map(len,groups))
        out[name]=dict(components=len(groups),largest=max(hist,default=0),histogram=dict(sorted(hist.items())))
        if name in expected:
            require(len(groups)==expected[name],'independent count drift '+name)
    out['references']=dict(unique=len(uses),shared=sum(n>1 for n in uses.values()),
            more_than_two=sum(n>2 for n in uses.values()),largest_coverage=max(uses.values(),default=0))
    return out

def queries(references,sfx):
    got=set()
    for u in references:
        r=reference(u)
        if r and sfx.domain(r[0]):
            got.add(hashval(r[1]+'?'+urlsplit(u.strip()).query))
    return got

def run(src,index,vcdb,first,primary,secondary,out):
    os.umask(0o077)
    prior_data=prior(index,vcdb,first)
    sfx=Suffix((src/'suffix.dat').read_text().splitlines())
    data=snapshot(src/'archive.tar.gz',src/'suffix.dat',prior_data)
    base,lookup=screen(data)
    require(base==json.loads((primary/'report.json').read_bytes()) and lookup==json.loads((primary/'restricted.json').read_bytes()),'first register drift')
    first_ids={k for g in lookup for k in [g['reference'],*g['related']]}
    first_records={k:data[k] for k in first_ids}
    srclinks={}
    with tarfile.open(src/'archive.tar.gz','r|gz') as t:
        for m in t:
            i=Path(m.name).stem
            if i in first_ids and m.isfile():
                srclinks[i]=queries(json.load(t.extractfile(m))['references'],sfx)
    primary_table=identifiers(first_records,srclinks)
    components=connect(primary_table,['event','org','ref'])
    require([[order(k) for k in [g['reference'],*g['related']]] for g in lookup]==
            [[sorted(map(order,first_ids))[idx] for idx in cluster] for cluster in components],'first clusters differ')
    report=json.loads((secondary/'corroboration.json').read_bytes())
    eu=json.loads((secondary/'private-links.json').read_bytes())
    require(pin(eu)==report['commitment'],'secondary inventory changed')
    eu_ids={k for g in eu['secondary'] for k in [g['reference'],*g['related']]}
    global_rows,receivers=load_tables(src)
    organizations,id_rows=corpus(src/'archive.tar.gz',sfx)
    actual_names={key for r in id_rows.values() for key in r['orgs']}
    actual_url={key for r in id_rows.values() for key in r['refs']}
    earlier_names={organizations.root('name:'+n) for n in prior_data[0]}
    rec=defaultdict(set)
    for r in receivers:
        name=normalize(r['name'])
        if name and r['incident_id'] in eu_ids:
            rec[r['incident_id']].add(organizations.root('name:'+name))
    secondary_records={}
    queries_eu={}
    for r in global_rows:
        k=r['incident_id']
        if k not in eu_ids:
            continue
        values=r['source_url'].split(';')
        urls,hosts=getrefs(values,sfx)
        require(len(hosts)>=2 and rec[k] and not rec[k]&(actual_names|earlier_names) and not urls&(actual_url|prior_data[1]),'reintroduced exposure')
        secondary_records[k]=dict(orgs=rec[k],refs=urls,event=k)
        queries_eu[k]=queries(values,sfx)
    secondary_table=identifiers(secondary_records,queries_eu)
    members=sorted(eu_ids,key=order)
    regrouped=connect(secondary_table,['event','org','ref'])
    require([[members[j] for j in g] for g in regrouped]==[[v['reference'],*v['related']] for v in eu['secondary']],'second grouping differs')
    counts=report['counts']
    summary=dict(primary=analysis(primary_table,base['pools']['primary']),
            secondary=analysis(secondary_table,{'all':counts['by_organization_and_citation'],'org':counts['by_organization_only']}),
            checked_secondary=len(secondary_records),known_reintroduced=0)
    out.mkdir()
    write(out/'sensitivity.json',summary)
    write(out/'opaque-inputs.json',dict(primary=primary_table,secondary=secondary_table))
    print({k:{name:v.get('components',v.get('largest_coverage')) for name,v in summary[k].items()}
          for k in ['primary','secondary']})

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
