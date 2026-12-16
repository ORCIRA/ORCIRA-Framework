"""Public arithmetic verification or full restricted measurement replay."""
from observed import *
import subprocess
from tempfile import TemporaryDirectory
from reconstruct import score


def check(study, measure, review):
    require(study['attempted']==study['admitted']==0 and study['provider_clusters']==1,'unit')
    years=study['per_year']
    require(study['dates']==sum(r['days'] for r in years.values()),'year census')
    require(study['sources']['dated_paths']==sum(r['listings'] for r in years.values()),'selection')
    health=sum(map(Counter,study['sources']['coverage'].values()),Counter())
    require(health['expected']==health['missing']+health['rows'] and health['usable']==health['rows'],'availability')
    hourly=sum(map(Counter,study['hourly'].values()),Counter())
    n=(LIMIT-FIRST).days*24*3
    require(sum(hourly.values())==n==measure['hours'] and measure['unresolved']==hourly['U'],'hour counts')
    require(measure['typed']==n*2 and measure['wrongDefiniteRejected']==(n+hourly['U'])*2,'probe counts')
    for v,pin in measure['pins'].items():
        require(sha((HERE.parents[1]/('v'+v)/'shared/core.definition.json').read_bytes())==pin,'graph changed')
    require(set(study['rules'])=={f'{p}-{k}' for p,k in RULES},'sensitivity set')
    for rule,group in study['rules'].items():
        for name in ('isolated','primary'):
            result=group[name]
            require(result==contrast(result['by_year']),'grouped estimate')
            require(sum(result['cells'].values())==result['pairs'],'paired count')
            require(set(result['by_year'])==set(map(str,YEARS)),'study years')
        cells=Counter(group['primary']['cells'])
        for k in 'YNU':
            require(sum(n for pair,n in cells.items() if pair[0]==k)+group['unmatched'].get(k,0)
                    ==group['anchors'].get(k,0),'anchor balance')
        require(sum(group['calendar'].values())==(LIMIT-FIRST).days,'study period')
        require(sum(group['anchors'].values())+sum(group['calibration'].values())==study['dates'],'strata')
        require(sum(group['calibration'].values())==years['2022']['days'],'pilot year')
    n=review['packets']
    require(review['matched_selection']==n and set(review['readers'])=={'A','B'},'readers')
    for a in review['readers'].values():
        row=a['total']
        require(row['due']==6*n and row['packets']==n and row['supported']<=row['direct']<=6*n,'recovery')
        require(row['complete']<=n and row['updated']<=2*n and row['renewed']<=n-review['amended']
                and row['changed']<=review['amended'],'revision counts')
        require(all(row[k]==sum(s[k] for s in a['phases']) for k in a['phases'][0]),'stages')
    require(review['agreement']['answers']==n*6,'agreement')
    print('Verified paired estimates, completeness, uncertainty, historical graph hashes and masked counts.')


def restricted(root, study, measure, review):
    days,pairs,data,info=series(root)
    # Only a later collection time may differ on a fresh identical download.
    for name,item in info['receipts'].items():
        item['retrieved']=study['sources']['receipts'][name]['retrieved']
    require(info==study['sources'],'wrong archive version')
    original=evaluate(days,pairs,data)
    require(report(days,pairs,original,info)==study,'measurement mismatch')
    with TemporaryDirectory() as tmp:
        independent=Path(tmp)/'reference.json'
        typed=Path(tmp)/'typed.json'
        subprocess.run(['node',HERE/'independent.mjs',root,independent],check=True)
        require(original==json.loads(independent.read_bytes()),'independent comparison drift')
        subprocess.run(['node',HERE/'measures.mjs',root,independent,HERE/'data/study.json',typed],check=True)
        require(json.loads(typed.read_bytes())==measure,'typed replay mismatch')
    if (root/'readers').exists():
        require(score(root)==review,'masked reconstruction drift')
        print('Verified both reader receipts against regenerated evidence and separate answer key.')
    else:
        print('No restricted reader materials. Reader replay skipped.')
    print('Verified source rows, index and matches, all hourly decisions and daily sensitivity cases.')


if __name__=='__main__':
    args=[json.loads((HERE/'data'/(name+'.json')).read_bytes()) for name in ['study','measure','audit']]
    check(*args)
    if len(sys.argv)==2:restricted(Path(sys.argv[1]).resolve(),*args)
    else:require(len(sys.argv)==1,'optional archive directory')
