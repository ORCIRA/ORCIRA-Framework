"""Recompute transfer metrics, preserving wrong, unsupported and missing answers."""
from dispatch import *
from collections import Counter
from statistics import mean,median
import csv,json,re,subprocess

def csvwrite(path,rows):
    with path.open('w',newline='') as f:
        if rows:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)

def anchor(r,loc):
    if not isinstance(loc,str) or not re.fullmatch(r'[FS][1-9][0-9]*',loc):return False
    return int(loc[1:])<=len(r['findings' if loc[0]=='F' else 'steps'])

def evidence_match(ans,fact,exhibits):
    refs=ans.get('refs') or []
    return bool(ans['a']==fact['a'] and refs and len(refs)==len(set(refs)) and set(refs)<=exhibits and
                any(set(t)<=set(refs) for t in fact['sets']))

def stats(rows):
    keys=['fidelity','stated','statedFidelity','anchored','explicitAnchor','initial','correct','verified','gained','lost','missing','uncertain','overclaim','corrected','unreported']
    counts=Counter()
    for r in rows:
        for k in keys:counts[k]+=int(r[k])
    all3=Counter((r['reader'],r['token']) for r in rows if r['verified'])
    return dict(reads=len(rows)//3,probes=len(rows),**counts,allThree=sum(n==3 for n in all3.values()))

def probe(r,ref,a,b,f,ids):
    allowed={'yes','no','unknown'}
    assert a['a'] in allowed|{'unstated'} and b['a'] in allowed and ref['a'] in allowed|{'unstated'}
    same=a['a']==ref['a']
    initial=a['a']==f['a']
    correct=b['a']==f['a']
    both=ref['a']!='unstated'
    return dict(sender=ref['a'],reported=a['a'],loc=a['loc'],expected=f['a'],checked=b['a'],refs=' '.join(b['refs']),
      fidelity=same,stated=both,statedFidelity=same and both,
      anchored=same and both and anchor(r,a['loc']),explicitAnchor=same and both and a['loc'] in ref['loc'],
      initial=initial,correct=correct,verified=evidence_match(b,f,ids),gained=correct and not initial,lost=initial and not correct,
      missing=a['a']=='unstated',uncertain=f['a']=='unknown',overclaim=f['a']=='unknown' and b['a']!='unknown',
      corrected=a['a']!=b['a'],unreported=not both,declared=b.get('action',''),actionMatch=b.get('action')==('add' if a['a']=='unstated' else 'agree' if b['a']==a['a'] else 'correct'))
def compute(out):
    src=load()
    check(inp,'reading.sha256')
    results=here/'results'
    for d in ['phase1','phase2','reference']:check(results/d)
    out.mkdir(exist_ok=True,parents=True)
    subprocess.run(['node',str(here/'audit.mjs'),str(out)],check=True)
    audit={(r['id'],r['author'][0]):r for r in read(out/'audit.json')}
    key={x['id']:x['facts'] for x in read(inp/'key.json')}
    title=['Message delivery','Publishing change','File transfer','Missing drive','Regional outage','Access review']
    cases=[dict(**x,facts=key[x['id']],title=title[i]) for i,x in enumerate(read(inp/'evidence.json'))]
    evidence={x['id']:{e['id'] for e in x['exhibits']} for x in cases}
    reference={r['token']:r for file in sorted((results/'reference').glob('*.json')) for r in read(file)}
    assert len(reference)==len(src)==18
    reports={}
    for k,r in src.items():
        cid,author=k
        ref=reference[r['token']]
        assert len(ref['answers'])==3
        for a in ref['answers']:
            assert type(a['loc'])==list and all(anchor(r['record'],x) for x in a['loc']),a
        reports[k]=dict(id=cid,author=author,token=r['token'],record=r['record'],ready=audit[k]['ready'],
          reference=ref['answers'],open=ref['open'],note=ref.get('note',''),readers=[])
    rows=[];summaries=[]
    paths=[]
    for k,report in reports.items():
        record=report['record']
        report['prompts']=src[k]['prompts']
        report['routes']=audit[k]['routes']
        for i,(s,route) in enumerate(zip(record['steps'],audit[k]['routes'],strict=True),1):
            paths.append(dict(id=k[0],author=k[1],step=i,question=s['q'],answer=s['a'],parent=s['from'],
                edge=route['edge'],loop=route['loop'],valid=route['valid'],depends=' '.join(map(str,s['deps'])),
                exhibits=' '.join(s['refs']),findings=' '.join(str(j) for j,f in enumerate(record['findings'],1) if i in f['via'])))
    csvwrite(out/'routes.csv',paths)
    for who,codes in assignments():
        r1,r2=[read(results/d/(who+'.json')) for d in ['phase1','phase2']]
        assert len(r1)==len(r2)==6
        assert sorted(r['token'] for r in r1)==sorted(r['token'] for r in r2)==sorted(src[k]['token'] for k in codes)
        for order,k in enumerate(codes,1):
            cid,author=k
            report=reports[k];r=report['record']
            item=dict(id=cid,author=author,reader=who[0],readerCode=who,token=report['token'],position=order)
            one,two=[next(x for x in group if x['token']==report['token']) for group in [r1,r2]]
            ref=reference[report['token']]
            reads=[]
            for n,(x,y,z,f) in enumerate(zip(one['answers'],two['answers'],ref['answers'],key[cid],strict=True),1):
                reads.append(dict(**item,number=n,claim=f['claim'],**probe(r,z,x,y,f,evidence[cid])))
            assert len(reads)==3
            rows.extend(reads)
            opens=one['open']
            match=bool(opens and opens in ref['open'] and one.get('reopen','').strip())
            summaries.append(dict(**item,**stats(reads),open=opens,reopen=one.get('reopen',''),documentedPause=bool(ref['open']),
               matchedPause=match,ease=one['ease'],verifyEase=two['ease'],friction=one.get('friction',''),verifyFriction=two.get('friction','')))
            report['readers'].append(dict(role=who[0],first=one['answers'],second=two['answers'],open=opens,reopen=one.get('reopen',''),
                ease=one['ease'],verificationEase=two['ease'],friction=one.get('friction',''),verifyFriction=two.get('friction','')))
    assert len(rows)==162 and all(sorted(y['role'] for y in x['readers'])==sorted(ROLES) for x in reports.values())
    def group(**kw):
        match=lambda r:all(r[k]==v for k,v in kw.items())
        selected=list(filter(match,summaries))
        return dict(**kw,**stats(list(filter(match,rows))),documentedPause=sum(r['documentedPause'] for r in selected),
          matchedPause=sum(r['matchedPause'] for r in selected),ease=median(r['ease'] for r in selected),verifyEase=median(r['verifyEase'] for r in selected))
    matrix=[group(author=a,reader=b) for a in ROLES for b in ROLES]
    totals=group()
    totals.update(ready=sum(x['ready'] for x in audit.values()),sources=len(audit))
    summary=dict(totals=totals,matrix=matrix,authors=[group(author=a) for a in ROLES],readers=[group(reader=a) for a in ROLES],
        cases=[group(id=k) for k in key])
    for name,table in [('matrix',matrix),('checks',rows),('readings',summaries),('cases',summary['cases']),('authors',summary['authors']),('readers',summary['readers'])]:
        csvwrite(out/(name+'.csv'),table)
    summary['sourceMetrics']=[]
    for (cid,a),report in reports.items():
        handoff=report['record']
        items=[x for x in rows if x['id']==cid and x['author']==a]
        entries=sum(not s['from'] for s in handoff['steps'])
        x=audit[cid,a]
        summary['sourceMetrics'].append(dict(id=cid,author=a,ready=x['ready'],steps=x['steps'],validSteps=x['validVisits'],entries=entries,
            moves=x['steps']-entries,loops=x['loops'],dependencies=sum(len(s['deps']) for s in handoff['steps']),
            findings=x['claims'],linked=x['linked'],refs=x['refs'],pauses=x['pauses'],
            explicit=sum(r['a']!='unstated' for r in report['reference']),
            fidelity=sum(r['fidelity'] for r in items),anchors=sum(r['explicitAnchor'] for r in items),verified=sum(r['verified'] for r in items)))
    csvwrite(out/'handoffs.csv',summary['sourceMetrics'])
    write(out/'summary.json',summary)
    data=dict(**summary,caseMetrics=summary['cases'],reports=list(reports.values()))
    data['cases']=cases
    data['briefs']=read(out/'summaries.json') if (out/'summaries.json').exists() else []
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    (out/'ORCIRA-transfer.html').write_text((here/'transfer.html').read_text().replace('__DATA__',raw))
    print(totals)
if __name__=='__main__':compute(Path(sys.argv[1]))
