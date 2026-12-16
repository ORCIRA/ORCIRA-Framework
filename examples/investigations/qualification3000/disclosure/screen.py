"""Mask before event review and exclude possible matches to earlier public screens offline."""
import tarfile,hashlib,json,csv,sys,re,unicodedata,collections
from pathlib import Path
def sha(data):return hashlib.sha256(data).hexdigest()
def normalized(s):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',str(s)).lower())
def read(root):
    p=root/'disclosures.csv'
    assert sha(p.read_bytes())=='84b6707960501aeff0bd60b91c8dae4af9590d6eecd869f3ec8033b1d245d146'
    rows=list(csv.DictReader(p.open()))
    assert len(rows)==8188
    return rows
def mask(s):
    s=' '.join(re.sub('\x1a+',"' ",s).split())
    s=re.split(r"(?i)\b(?:in response to|as a result of (?:ocr|this investigation)|following (?:the|an) investigation|to mitigate|as part of (?:the|its) corrective|as (?:a )?corrective action|as part of its mitigation|in response,|corrective actions)\b",s)[0]
    return s[:550].strip()
def run(root):
    rows=read(root)
    intake=root.parent/'core-3000-intake-local'
    ca=[r['Organization Name'] for r in csv.DictReader((intake/'ca.csv').open())]
    wa=[r['name'] for r in json.loads((intake/'wa.json').read_bytes())]
    names={normalized(x)[:12] for x in ca+wa}
    orgs=set();affected=set();old=set();groups=collections.Counter()
    vcdb=root/'vcdb.tar.gz'
    assert sha(vcdb.read_bytes())=='addec1574ec1fd1f05d0914580b07926b375f6838a1ea7c4a1273607be131da8'
    with tarfile.open(vcdb,mode='r|gz') as f:
        for m in f:
            if not m.isfile() or '/data/json/' not in m.name or not m.name.endswith('.json'):continue
            raw=f.extractfile(m).read()
            try:d=json.loads(raw)
            except ValueError:
                groups['unreadable']+=1
                for s in re.findall(rb'"victim_id"\s*:\s*"([^"]+)"',raw):orgs.add(normalized(s.decode(errors='replace'))[:12])
                continue
            groups[m.name.split('/')[-2]]+=1
            orgs.add(normalized(d.get('victim',{}).get('victim_id',''))[:12])
            year=d.get('timeline',{}).get('incident',{}).get('year',0)
            try:year=int(year)
            except:year=0

            old.add(normalized(d.get('summary',''))[:64])
            n=d.get('attribute',{}).get('confidentiality',{}).get('data_total')
            if n:affected.add((str(n),year))
    multi=collections.Counter(normalized(r['name'])[:12] for r in rows)
    texts=collections.Counter(normalized(r['description'])[:64] for r in rows)
    kept=[];counts=collections.Counter()
    for i,r in enumerate(rows):
        org=normalized(r['name'])[:12]
        message=r['description'];sig=normalized(message)[:64]
        n=r['individuals_affected']; y=int(r['submission_date'][:4])
        if y<2016 or y>2023:reason='other year'
        elif r['breach_type'] not in ['Unauthorized Access/Disclosure','Loss','Improper Disposal','Other','Theft'] or r['business_associate_present']!='No':reason='other type or shared party'
        elif len(message)<350:reason='short'
        elif re.search(r'(?i)hack|password|malware|exploit|intrusion|ransom|phish|vulnerab|attack|\bcredentials|https?://|@|suicide|gunpoint|firearm|weapon|sexual|alcohol|substance (?:abuse|use)|diagnosis of|pregnan|\bHIV\b|aids clinic|social media photo|violence|lawsuit|reproductive|psychia|assault|blackmail|social engineering|malicious|extort|spam|identity theft|account takeover',str(r)):reason='excluded content'
        elif not org or org in names:reason='state archive'
        elif org in orgs or sig in old:reason='earlier name or text'
        elif any((n,y-u) in affected for u in (0,1,2)):reason='ambiguous size'
        elif multi[org]>1 or texts[sig]>1:reason='shared org or text'
        else:
            reason='available'
            kept.append([i,r['submission_date'],r['breach_type'],r['breach_location'],n,mask(message.replace(r['name'],'the organization'))])
        counts[reason]+=1
    print(counts,groups)
    out=root/'Selection';out.mkdir(exist_ok=True)
    for filename,body in [('options.txt','\n'.join(json.dumps(v) for v in kept)+'\n'),('counts.json',json.dumps(counts,sort_keys=True))]:
        p=out/filename
        if not p.exists():p.write_text(body)
        assert p.read_text()==body
if __name__=='__main__':run(Path(sys.argv[1]))
