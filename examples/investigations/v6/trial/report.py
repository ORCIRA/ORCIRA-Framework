"""Reproduce the trial tables and self-contained comparison from frozen responses and reviews."""
from score import compare,Counter,Path,sys,inputs,read,home,write,table,digest,questions,json
from friction import triage
from shutil import copyfile

titles=['How many print jobs?','A board shared for eight minutes','Preview, cache or document open?',
        'Five terminals, three replies','Two workspaces named Orchard','Which tablet changed hands?',
        'Five rejections and a refresh','Two transfers, one late receipt','The missing minute','Queued, dispatched or delivered?']
insights=[
 'All four traced the ticket back to the message. No run could count distinct print jobs from overlapping records. Keep one confirmed job and leave the total open.',
 'All four confirmed thumbnail access. The wider question covers every outsider and the full board during revision 74. Two missing log sources leave it open.',
 'All four left the laptop open unresolved. Three runs stretched what the records proved about the delivered revision or the preview worker.',
 'All four used the same two steps. They described individual terminals separately. Those results need to remain traceable when the group answer is unknown.',
 'An approved destination, a matching name and a stored object can point to different workspaces. Keep each attempt separate and follow its immutable IDs.',
 'The serial identifies the device used for sign-in. The loan desk recorded only a tag. No investigator treated that as proof of which device changed hands.',
 'The later request used an existing session. Timing cannot establish a link to the prompts. Reference 3 assumes a personal assignee who is never named. Treat it as a disputed benchmark.',
 'All four reached a recovery check by a detour. The canceled task, the later successful transfer and the older snapshot need separate evidence.',
 'All four checked the interval ending at 12:09. Only B and D explicitly called it the earliest verified recovery. The missing minute leaves the actual first recovery open.',
 'All four wanted a path from queue commitment to dispatch and destination receipt. The available receipt belongs to a different version and queue item.']
def keyed(review,kind):
    source=[r for pair in ['ac','bd'] for r in read(review/(pair+'_'+kind+'.json'))]
    index={(r['id'],r['participant']):r for r in source}
    assert len(index)==len(source)==40
    return index

def compile_trial(folder):
    review=folder/'review'
    for sub in ('blind','review'):
        (folder/sub).mkdir(exist_ok=True,parents=True)
        for source in (home/'observations'/sub).glob('*.json'):
            target=folder/sub/source.name
            if target.exists():assert digest(target)==digest(source),target
            else:copyfile(source,target)
    for line in (inputs/'submissions.sha256').read_text().splitlines():
        h,f=line.split()
        assert digest(review/f)==h,f
    runs,flags=compare(folder)
    run={(c['id'],p):c for p in runs for c in runs[p]}
    friction=triage(review)
    for r in friction:
        o=run[r['packet'],r['agent']]['stuck'][int(r['report'])-1]
        o['assessment']=r['assessment'];o['theme']=r['theme']
    usage=[]
    for pair in ['ac','bd']:
        for m in read(review/(pair+'_usage.json')):
            cid,p,n=m['id'],m['participant'],m['step']
            step=run[cid,p]['steps'][n-1]
            assert m['severity'] in ['clear','review'] and n>0
            note=('Question mismatch' if m['severity']=='clear' else 'Check scope')+' · '+m['reason']
            flags[cid][p].setdefault(str(n),[]).append(note)
            usage.append(dict(**m,question=step['q'],answer=step['a'],claim=step['claim']))
    table(review/'usage.csv',usage)
    first,second,direct=(keyed(review,v) for v in ('grade1','grade2','direct'))
    key=read(inputs/'key.json')
    ids=[c['id'] for c in key]
    grades={cid:{} for cid in ids}
    rows=[];disputes=0
    for case in key:
        cid=case['id']
        for p in runs:
            a,b,d=(r[cid,p] for r in (first,second,direct))
            assert len(a['grades'])==len(b['grades'])==len(d['direct'])==3
            result=[]
            for i,fact in enumerate(case['facts']):
                one,two=a['grades'][i],b['grades'][i]
                grade=one;note=''
                if one!=two:
                    disputes+=1
                    assert (cid,p,i)==('K07','D',2)
                    grade='supported'
                    note='D step 12 leaves the exact session operator unidentified, as do A and C. The source does not establish a personal assignee. Exclude this item for all four in sensitivity results.'
                n=d['direct'][i]
                assert 0<=n<=len(run[cid,p]['steps'])
                result.append(grade)
                rows.append(dict(packet=cid,agent=p,item=i+1,claim=fact['claim'],expected=fact['outcome'],
                    reviewer1=one,location1=a['locations'][i],reviewer2=two,location2=b['locations'][i],
                    grade=grade,adjudication=note,disputedKey=int(cid=='K07' and i==2),directStep=n or '',
                    question=run[cid,p]['steps'][n-1]['q'] if n else ''))
            grades[cid][p]=result
            run[cid,p]['direct']=d['direct']
    table(review/'grades.csv',rows)
    results=dict(assessments=len(rows),agreement=len(rows)-disputes,grades=Counter(x['grade'] for x in rows),
                 withoutDisputedKey=Counter(x['grade'] for x in rows if not x['disputedKey']),
                 direct=sum(bool(x['directStep']) for x in rows),
                 supportedWithoutSingleStep=sum(not x['directStep'] and x['grade']=='supported' for x in rows),
                 friction=Counter(x['category'] for x in friction),usage=Counter(x['severity'] for x in usage))
    write(review/'results.json',results)
    print(results)
    data=dict(evidence=read(inputs/'evidence.json'),key=key,titles=dict(zip(ids,titles,strict=True)),
        insights=dict(zip(ids,insights,strict=True)),questions={k:v['prompt'] for k,v in questions.items()},
        runs=runs,flags=flags,grades=grades)
    template=(home/'compare.template.html').read_text()
    assert template.count('/*DATA*/')==1
    (folder/'ORCIRA-blind.html').write_text(template.replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')))

if __name__=='__main__':compile_trial(Path(sys.argv[1]))
