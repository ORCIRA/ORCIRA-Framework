"""Render reviewed navigation, reference grades and cited evidence offline."""
from study import study,home,hashcode,read,table,write,Counter,Path,sys,arms
names=['Two presses, one counter value','Rendered score, incomplete export','Booth delivery and playback',
       'The switched equipment case','Four recorders, one timeout','Custody and actual use',
       'Five transmissions, how many requests?','A stored copy and a backup','Six pillows at handover','Two editions at the cabinet']
notes=[
    'Both machines recorded run 0417. The press ID distinguishes them. A ticket and its accounting import add no impressions. Three draft 7 runs omitted the exact count for press LP.',
    'The marked part was read. Preparation of a clean export does not prove release. All four draft 7 runs also asked whether anyone looked at the page.',
    'The booth received a different recording. Both ledgers cover the half-hour. Playback remains open, and six answers omitted the time limit.',
    'The recorded serial identifies the logger that changed hands. All four draft 7 runs wanted to connect the handoff to a later independent hardware reading.',
    'A setting outside the limit disproves universal compliance. A timeout leaves one recorder unresolved. A configuration reading alone cannot establish actual retention.',
    'The original handoff and the later use are documented separately. A name on a checkout record cannot identify the person who used the gauge later.',
    'Five transmissions do not establish five physical presses. Preserve two confirmed presses and uncertainty about a possible third.',
    'The destination verified revision 18. An earlier restore and a tape write check cannot identify the version on the tape.',
    'Both groups handled the roster without reporting obstacles. Four slots held cards. Keep the two supported negative results with the positive ones.',
    'A successful display under one account and a print under another are distinct events. The cabinet record cannot identify the person operating it.']
def render(out):
    data=study(out/'study')
    packets=sorted(data['key'])
    data['titles']=dict(zip(packets,names,strict=True))
    data['notes']=dict(zip(packets,notes,strict=True))
    responses=data['runs']
    data['grades']={name:{} for name in responses}
    lookup={hashcode('orcira-review-'+cid+a)[:8]:(cid,a) for cid in packets for a in responses}
    rows=[]
    for group in range(1,6):
        for r in read(home/'reviews'/f'g{group}.json'):
            cid,a=lookup.pop(r['token'])
            version='6' if a in arms['6'] else '7'
            assert len(r['grades'])==len(r['loc'])==3
            data['grades'][a][cid]=r['grades']
            for i,grade in enumerate(r['grades']):
                assert grade in ['supported','partial','omitted','abstain','wrong']
                rows.append(dict(version=version,packet=cid,agent=a,reference=i+1,grade=grade,
                    location=r['loc'][i],claim=data['key'][cid]['facts'][i]['claim'],notesForRun=r['note']))
    assert not lookup
    table(out/'study/grades.csv',sorted(rows,key=lambda r:(r['packet'],r['agent'],r['reference'])))
    flags=[]
    for pair in ('ab','cd','ef','gh'):
        for f in read(home/'reviews'/f'usage_{pair}.json'):
            assert f['agent'].lower() in pair and f['step']>0
            step=responses[f['agent']][f['packet']]['steps'][f['step']-1]
            step['review']=f['reason']
            flags.append(dict(**f,question=step['q'],claim=step['claim']))
    table(out/'study/usage.csv',flags)
    for v,agents in arms.items():
        data['summary'][v]['reviewFlags']=sum(f['agent'] in agents for f in flags)
        data['summary'][v]['grades']=Counter(row['grade'] for row in rows if row['version']==v)
    print(data['summary'])
    write(out/'study/results.json',data['summary'])
    template=(home/'viewer.html').read_text()
    assert template.count('/*DATA*/')==1
    (out/'ORCIRA-draft7.html').write_text(template.replace('/*DATA*/',__import__('json').dumps(data,ensure_ascii=False).replace('<',r'\u003c')))
if __name__=='__main__':render(Path(sys.argv[1]))
