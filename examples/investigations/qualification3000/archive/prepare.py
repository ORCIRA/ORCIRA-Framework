"""Reproduce archived messages only from the pinned local research copy. No outbound requests."""
from pathlib import Path
import csv,json,sys,hashlib,re,datetime as dt
def digest(b):return hashlib.sha256(b).hexdigest()
def write(p,txt):
    p.parent.mkdir(exist_ok=True,parents=True)
    if p.exists() and p.read_text()!=txt:raise ValueError('frozen '+p.name)
    if not p.exists():p.write_text(txt)
def read(p):return json.loads(p.read_text())
def stamp(x):
    s=x['Update_Timestamp']
    t=dt.datetime.strptime(s.split('. ')[-1][:-4].strip(),'%b %d, %Y - %H:%M')
    return t+dt.timedelta(hours={'PST':8,'PDT':7}[s[-3:]])
def clean(x):return ' '.join(x.split())
def frames(root):
    desc=read(root/'llm-citation.json')['data']['attributes']
    assert desc['doi']=='10.5281/zenodo.14018219' and desc['rightsList'][0]['rightsIdentifier']=='cc-by-4.0'
    tree=read(root/'llm-service-analysis.tree.json')
    assert tree['sha']=='36c45981a1dec9fccbadb2f7984de55c9cc8af9c'
    assert digest((root/'incident_stages.csv').read_bytes())=='1fc74e3961a0eb2266d96880e7ed91531d99a9df847c1437df4cb8f85479978a'
    raw={};n=0
    for entry in tree['tree']:
        if 'raw_data/incident/2024-08-31/' not in entry['path'] or not entry['path'].endswith('.csv'):continue
        n+=1
        p=root/'timeline'/Path(entry['path']).parent.name/Path(entry['path']).name
        b=p.read_bytes()
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==entry['sha']
        for row in csv.DictReader(p.open()):
            key=row['Incident_Link'].split('/')[-1]
            assert key not in raw
            raw[key]=(entry['sha'],row)
    assert len(raw)==542 and n==25
    data=list(csv.DictReader((root/'incident_stages.csv').open()))
    assert len(data)==542 and {r['incident_id'] for r in data}==set(raw)
    return data,raw
def compose(root):
    data,raw=frames(root)
    src=root/'Screening'
    choices={v[0]:v for v in map(json.loads,(src/'choices.txt').read_text().splitlines())}
    selected=[x.split('|') for x in (src/'selected.txt').read_text().splitlines() if x]
    assert len(selected)==25
    selected.sort(key=lambda x:digest(data[int(x[0])]['incident_id'].encode()))
    output={};docs={}
    for j,(idx,kind,why) in enumerate(selected):
        i=int(idx)
        r=data[i];event=r['incident_id'];blob,a=raw[event]
        u=sorted(json.loads(a['Updates']),key=stamp)
        day=stamp(u[0]).date().isoformat()
        facts=[[stamp(b).strftime('%H:%M'),b['Update_Title'],b['Update_Body']] for b in u]
        assert choices[i]==[i,r['provider'],day,r['Incident_Title'],a['Service'],facts]
        assert stamp(u[-1]).date().isoformat()==day and stamp(u[-1])>stamp(u[0])
        assert clean(a['Incident_Title'])==clean(r['Incident_Title'])
        part='ABCDE'[j//5];code=part+f'{j%5+1:02}'
        scope=clean(a['Service'])
        records=[('report header','Reported issue: '+clean(a['Incident_Title'])+('. '+scope if scope else ''))]
        records.extend((f'notice at {time}',f'{time} UTC. {title}. {clean(text)}') for time,title,text in facts)
        assert 3<=len(records)<=18
        sources={chr(66+k):dict(label=l,text=t) for k,(l,t) in enumerate(records)}
        row=dict(code=code,org='Service '+r['provider'].capitalize(),mechanism=kind.strip(),day=day,
            interval=facts[0][0]+'-'+facts[-1][0],alert=clean(a['Incident_Title']),sources=sources)
        docs[code]=dict(event=event,origin=r['provider'],blob=blob,index=i,decision=why.strip(),pattern=kind.strip())
        output[code]=row
    for key in ('day','alert','mechanism'):assert len({r[key].casefold() for r in output.values()})==25,key
    for part in 'ABCDE':
        cases=[c for c in output if c.startswith(part)]
        corrected=min(cases,key=lambda c:digest(('revisions/'+docs[c]['event']).encode()))
        pages=[]
        for c in cases:
            row=output[c]
            docs[c]['revised']=c==corrected
            pages.append(' | '.join([c,row['day'],row['interval']+' UTC',row['alert'],'SIMULATED REVISIONS' if c==corrected else 'INITIAL ONLY']))
            pages.extend(k+' '+v['text'] for k,v in row['sources'].items())
            pages.append('')
        write(root/('Author'+part)/'facts.txt','\n'.join(pages))
        write(root/('Author'+part)/'TASK.md',Path(__file__).with_name('AUTHOR.md').read_text())
    for name,d in [('records',output),('origins',docs)]:write(root/(name+'.json'),json.dumps(d,sort_keys=True,ensure_ascii=False))
if __name__=='__main__':compose(Path(sys.argv[1]))
