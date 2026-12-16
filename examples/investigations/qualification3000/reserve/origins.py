"""Assign only minimal metadata to isolated eligibility readers. No keys, graph or investigation tasks."""
from registry import *
from curator import check
import shutil

def clean(text):
    text=re.sub(r'https?://\S+|\S+@\S+|\b[A-Z]{2,7}-\d{4}-\d{3,10}\b|(?:\d{1,3}\.){3}\d{1,3}|\b[0-9a-f]{32,}\b','[omitted]',text,flags=re.I)
    text=re.sub(r'\b[a-z0-9._-]+\.(?:com|org|net|de|fr|it|io|co|uk|ca|au|us|edu|gov|int|ru|jp|cn)\b','[omitted]',text,flags=re.I)
    return ' '.join(text.split())

def create(source,first):
    require(digest(source/'archive.tar.gz')==SHA,'changed edition')
    keys=json.loads((first/'restricted.json').read_bytes())
    require(pin(keys)==json.loads((first/'report.json').read_bytes())['primary_register'] and len(keys)==119,'source drift')
    index={v['reference']:v for v in keys}
    samples={}
    with tarfile.open(source/'archive.tar.gz','r|gz') as tar:
        for m in tar:
            i=m.name.split('/')[-1].split('.')[0]
            if i not in index or not m.isfile():
                continue
            raw=tar.extractfile(m).read()
            require(hashlib.sha256(raw).hexdigest()==index[i]['source_digest'],'file changed')
            en=json.loads(raw)['texts']['en']
            public=[clean(en['summary'])]
            public.extend(x['date']+' '+clean(x['event']) for x in en['timeline'] if day(x.get('date')))
            samples[order(i)]='\n'.join(public)
    require(len(samples)==119,'missing cards')
    return samples

def pack(data,role):
    ids={f'W{j:03}':code for j,code in enumerate(sorted(data,key=lambda x:hashval(role+'|'+x)),1)}
    contents='\n\n'.join('## '+k+'\n'+data[v] for k,v in ids.items())+'\n'
    return ids,contents

def launch(src,screen,out):
    samples=create(src,screen)
    for role in ['X1','X2']:
        directory=out/role
        directory.mkdir(mode=0o700)
        for p in ['CURATE.md','curator.py']:
            shutil.copyfile(HERE/p,directory/p)
        key,inputs=pack(samples,role)
        (directory/'cards.txt').write_text(inputs)
        write(out/(role+'-index.json'),key)
        print(role,len(key),hashval(inputs))

def final(src,screen,out):
    samples=create(src,screen)
    assessments=[]
    held=set()
    pairs=set()
    for role in ['X1','X2']:
        directory=out/role
        key,inputs=pack(samples,role)
        require(key==json.loads((out/(role+'-index.json')).read_bytes()) and inputs==(directory/'cards.txt').read_text(),'packet drift')
        for p in ['CURATE.md','curator.py']:
            require(digest(HERE/p)==digest(directory/p),'role drift')
        decisions=check(directory/'decisions.txt',set(key))
        mapped={}
        for k,v in decisions.items():
            if v['links']:
                held.add(key[k])
            for j in v['links']:
                held.add(key[j])
                pairs.add(tuple(sorted([key[k],key[j]])))
            mapped[key[k]]=[v['status'],v['group']]
        assessments.append(mapped)
    a,b=assessments
    joint=[k for k in sorted(samples) if a[k][0]==b[k][0]=='pass']
    clear=[k for k in joint if a[k][1]==b[k][1] and k not in held]
    summary=dict(n=len(samples),same_status=sum(a[k][0]==b[k][0] for k in samples),
        both_pass=len(joint),same_family_pass=sum(a[k]==b[k] for k in joint),
        linked_members=len(held),linked_pairs=len(pairs),advance=len(clear),
        individual=[dict(Counter(x[0] for x in v.values())) for v in assessments],
        eligible_codes=pin(clear),actual_cases=0)
    write(out/'eligible.json',clear)
    write(out/'origins.json',summary)
    print(summary)
if __name__=='__main__':
    os.umask(0o077)
    for row in (HERE/'origins.sha256').read_text().splitlines():
        h,f=row.split('  ')
        require(digest(HERE/f)==h,'method drift')
    {'launch':launch,'final':final}[sys.argv[1]](*map(Path,sys.argv[2:]))
