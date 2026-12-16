"""Second-pass reference checks. No effect on admissions or the primary outcome."""
from consensus import *
from judge import inspect
import adjudication

def input_data(root,role):
    cases=authored(root)
    pre=read(root/'opening-lock.json')
    need(cases==read(root/'proposals.json'),'case drift')
    opening,records=[],[]
    readers=defaultdict(list)
    for letter in 'YZ':
        for n in [1,2]:
            d=root/(letter+str(n))
            need(read(d/'packet.json')==batch(cases,letter,n-1),'batch drift')
            need(pre[d.name]==digest(d/'opening.txt'),'opening changed')
            o,r=review_receipt(d)
            for k in o: readers[k].append((o[k],r[k]))
    for k in sorted(cases,key=lambda x:commit([role,x])):
        p=cases[k]
        section={i:p[i] for i in ['org','day','interval','alert']}
        row=dict(section,id=k,sources=p['sources'],updates=p['updates'],issues=[])
        need(len(readers[k])==2,'missing reader')
        for j,q in enumerate(p['claims']):
            code=k+'.'+str(j+1)
            if any(o[j]!=q['opening'] for o,_ in readers[k]):
                opening.append(dict(section,id=code,text=q['text']))
            choices=[]
            ratings=[r[j] for o,r in readers[k]]
            disputed=any(r['quality']=='flag' for r in ratings)
            for t,x in enumerate(q['key']):
                offered=[x]+[r['key'][t] for r in ratings]
                if len({v['answer'] for v in offered})>1 or not set.intersection(*(set(v['sources']) for v in offered)):
                    disputed=True
                options={v['answer']+':'+s for v in offered for s in (v['sources'] or ['-'])}
                choices.append(sorted(options,key=lambda v:commit([role,code,t,v])))
            if disputed: row['issues'].append(dict(id=code,text=q['text'],options=choices))
        if row['issues']: records.append(row)
    return dict(opening=opening,evidence=records),cases,readers

def issue(root):
    for lane in ['J1','J2']:
        d=root/lane
        d.mkdir(mode=0o700)
        b,_,_=input_data(root,lane)
        for f in adjudication.FILES:
            shutil.copyfile(EN/f,d/f)
        store(d/'packet.json',b)
        (d/'alerts.txt').write_text(adjudication.show(b))
        print(lane,len(b['opening']),sum(len(v['issues']) for v in b['evidence']))

def adjudicate(root):
    findings=[]
    for lane in ['J1','J2']:
        b,cases,readers=input_data(root,lane)
        d=root/lane
        need(read(d/'packet.json')==b and (d/'alerts.txt').read_text()==adjudication.show(b),'changed dispute')
        for f in adjudication.FILES: need(digest(EN/f)==digest(d/f),'judge method drift')
        findings.append(inspect(d))
    a,b=findings
    held=defaultdict(set)
    tally=Counter()
    original=read(root/'held.json')
    resolutions={}
    for k,p in cases.items():
        resolved,_,flags=reconcile(p,readers[k])
        if 'lineage' in original.get(k,[]): held[k].add('lineage')
        for j,q in enumerate(resolved['claims'],1):
            tag=k+'.'+str(j)
            if tag in a[0]:
                x,y=[v[0][tag]['opening'] for v in findings]
                tally['opening_reviewed']+=1
                if x==y and x!='hold':
                    q['opening']=x
                    tally['opening_resolved']+=1
                else: held[k].add('opening')
            if tag in a[1]:
                tally['evidence_reviewed']+=1
                x,y=[v[1][tag] for v in findings]
                if x['hold'] or y['hold']: held[k].add('dispute')
                else:
                    keys=[]
                    for l,r in zip(x['key'],y['key']):
                        sets=sorted(set(l['sources'])&set(r['sources']))
                        if l['answer']==r['answer'] and sets: keys.append(dict(answer=l['answer'],sources=sets))
                    if len(keys)==3:
                        q['key']=keys
                        tally['evidence_resolved']+=1
                    else: held[k].add('dispute')
        # Revalidate the fixed correction schedule and alert denominator on the adjudicated key.
        if k not in held:
            opening=''.join(q['opening'] for q in resolved['claims'])
            mirror=[dict(q,quality='ok') for q in resolved['claims']]
            _,_,defects=reconcile(resolved,[(opening,mirror),(opening,mirror)])
            if defects: held[k].update(defects)
            else: resolutions[k]=resolved
    base=read(root/'provisional.json')
    need(set(base)<=set(resolutions),'lost a unanimous result')
    tally.update(secondary_eligible=len(resolutions),secondary_held=len(held),
            additional_diagnostic=len(resolutions)-len(base),primary_unchanged=len(base),trial_credit=0)
    return dict(tally),dict(diagnostic=resolutions,held={k:sorted(v) for k,v in held.items()})

def final(root):
    tally,details=adjudicate(root)
    for k,v in [('diagnostic.json',details),('resolution.json',tally)]:
        if (root/k).exists(): need(read(root/k)==v,'changed ruling')
        else: store(root/k,v)
    print(tally)

if __name__=='__main__':
    os.umask(0o077)
    {'issue':issue,'final':final}[sys.argv[1]](Path(sys.argv[2]))
