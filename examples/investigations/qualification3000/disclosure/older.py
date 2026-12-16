"""Mask before event review and exclude possible matches to earlier public screens offline."""
import tarfile,hashlib,json,csv,sys,re,unicodedata,collections
from pathlib import Path
def sha(data):return hashlib.sha256(data).hexdigest()
def normalized(s):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',str(s)).lower())
def read(root):
    p=root/'ocr.csv'
    assert sha(p.read_bytes())=='72e3f72a7558ae59a24a2eb8b524e8b4a4f5ff2e42333ee8472a5cba2f6adbe1'
    rows=list(csv.DictReader(p.open()))
    assert len(rows)==1151
    return rows
def mask(s):
    s=' '.join(re.sub('\x1a+',"' ",s).split())
    s=re.split(r"(?i)\b(?:in response to|as a result of (?:ocr|this investigation)|following (?:the|an) investigation|to mitigate|as part of (?:the|its) corrective|as (?:a )?corrective action|as part of its mitigation|in response,|corrective actions)\b",s)[0]
    return s[:600].strip()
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
            if year>2014:continue
            old.add(normalized(d.get('summary',''))[:64])
            n=d.get('attribute',{}).get('confidentiality',{}).get('data_total')
            if n:affected.add((str(n),year))
    multi=collections.Counter(normalized(r['Name.of.Covered.Entity'])[:12] for r in rows)
    texts=collections.Counter(normalized(r['Web.Description'])[:64] for r in rows)
    kept=[];counts=collections.Counter()
    for i,r in enumerate(rows):
        org=normalized(r['Name.of.Covered.Entity'])[:12]
        message=r['Web.Description'];sig=normalized(message)[:64]
        n=r['Individuals.Affected']; y=int(r['Breach.Submission.Date'][:4])
        if len(message)<350:reason='short'
        elif re.search(r'(?i)hack|password|malware|exploit|intrusion|ransom|phish|vulnerab|attack|\bcredentials|https?://|@|suicide|gunpoint|firearm|weapon|sexual',str(r)):reason='excluded content'
        elif not org or org in names:reason='state archive'
        elif org in orgs or sig in old:reason='earlier name or text'
        elif any((n,y-u) in affected for u in (0,1,2)):reason='ambiguous size'
        elif multi[org]>1 or texts[sig]>1:reason='shared org or text'
        else:
            reason='available'
            kept.append([i,r['Breach.Submission.Date'],r['Type.of.Breach'],r['Location.of.Breached.Information'],n,mask(message.replace(r['Name.of.Covered.Entity'],'the organization'))])
        counts[reason]+=1
    print(counts,groups)
    out=root/'Screen';out.mkdir(exist_ok=True)
    for filename,body in [('options.txt','\n'.join(json.dumps(v) for v in kept)+'\n'),('counts.json',json.dumps(counts,sort_keys=True))]:
        p=out/filename
        if not p.exists():p.write_text(body)
        assert p.read_text()==body
if __name__=='__main__':run(Path(sys.argv[1]))
