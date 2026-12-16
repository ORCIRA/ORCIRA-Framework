"""Replay and reconcile the paired 25-case pilot. Only aggregate measures leave the role folders."""
import sys,random
from collections import Counter
from pathlib import Path
from statistics import fmean
from pilot import BASE,FIELD,f,cohort,review,assign,render
from score import archive,roster

def contrasts(cases):
    def frac(c,k):
        if k=='net':return (c['second']-c['opening'])/c['opening_due']
        if k=='assessments':return c[k]
        return c[k]/c['opening_due' if k=='second' else 'due']
    def sample(values):
        rng=random.Random(141125)
        draws=sorted(fmean(rng.choices(values,k=len(values))) for _ in range(10000))
        return [round(draws[i],3) for i in (249,9749)]
    delta={}
    for arm in ('11','N'):
        for name in ('second','net','supported','assessments'):
            weight=1 if name=='assessments' else 100
            v=[weight*(frac(cases[i]['14']['counts'],name)-frac(cases[i][arm]['counts'],name)) for i in sorted(cases)]
            blocks=[fmean(v[i:i+5]) for i in range(0,len(v),5)]
            delta['14 minus '+arm+' '+name]=dict(mean=round(fmean(v),3),cases=sample(v),sessions=sample(blocks),
                    above=sum(t>0 for t in v),tied=v.count(0),below=sum(t<0 for t in v))
    return delta

def collect(root,seal,previous,premises,blocks):
    rows=cohort(root,seal)
    cfg=f.load(root/'study.json')
    f.need(cfg['config']==f.pin(assign(rows)) and cfg['graphs']==f.DIGEST and cfg['roster']==f.SEAL,'assignment')
    index=roster(seal,previous,premises)
    cases,pins=archive(root,rows,index,blocks)
    f.need(set(cases)=={i for n in blocks for i in range(n*5-4,n*5+1)},'case IDs')
    f.need(len(pins)==len(blocks)*6,'role receipts')
    for b in blocks:
        lookup,runs=review.project(root,rows,b)
        grades=review.grade_check.parse(root/f'R{b:02}')
        for tag,(n,a,i) in lookup.items():
            report=runs[n][a][1][i]
            bad=grades[tag][5]
            cases[n][a]['counts']['new_mismatch']+=sum(report[k]['phase']==i for k in bad)
            if i:continue
            x,y=grades[tag][:2]
            c=cases[n][a]['counts']
            for j,t in enumerate(rows[n]['claims']):
                if t['opening']=='a':c[{'11':'kept','10':'lost','01':'gained','00':'neither'}[x[j]+y[j]]]+=1
            f.need(c['opening']+c['gained']-c['lost']==c['second'],'plans')
            state=runs[n][a][1][0]
            c['context']=int(any(v['refs'] for v in state.values()))
            c['initial_limit']=int(len(state)==14)
    def summarize(keys):
        arm={a:Counter() for a in f.ARMS}
        for n in keys:
            for a in f.ARMS:arm[a].update(cases[n][a]['counts'])
        return arm
    results=summarize(cases)
    for a,c in results.items():
        f.need(c['corrected']==len(blocks) and c['snapshots']==len(blocks)*7,'corrections')
        f.need(c['due']==c['missing']+c['explicit'],'denominator')
    groups={key:summarize([n for n in cases if rows[n]['code'][0]==key]) for key in sorted({rows[n]['code'][0] for n in cases})}
    for tag,flag in [('revisions',True),('initial_only',False)]:
        groups[tag]=summarize([n for n in cases if bool(cases[n]['11']['counts']['corrected'])==flag])
    return results,dict(rows=cases,pins=pins),groups

def run(args):
    root,seal,prev,premises=map(Path,args[:4])
    blocks=list(map(int,args[4:])) or list(range(6,11))
    data,raw,groups=collect(root,seal,prev,premises,blocks)
    if len(args)>4:
        print('Verified block receipts',len(raw['pins']))
        return
    f.need(all((c['opening_due'],c['due'])==(87,153) for c in data.values()),'same 25')
    f.save(root/'pilot-scores.json',raw)
    results=dict(development_repeats=25,new_investigations=0,additional_qualification=0,groups=groups,arms=data,
            configuration=f.pin(f.load(root/'pilot.json')),private_receipt=f.pin(raw),paired=contrasts(raw['rows']))
    f.save(BASE/'data'/'pilot.json',results)
    for a,c in data.items():
        print(a,*[c[k] for k in 'opening second gained lost correct supported complete_supported complete_reconstruction unsupported scope_shifts stale reassessed dependencies assessments'.split()])
    print(results['paired'])
if __name__=='__main__':run(sys.argv[1:])
