"""Exploratory matched view of the two completed .11 versus .15 studies."""
from audit import *

def compare_batches(last,now):
    rows={}
    for low,folder,file in ((126,last,B),(151,now,HERE)):
        batch=f'{low}-{low+24}.json'
        d=load(folder/'scores'/batch)
        need(pin(d)==load(file/'data'/batch)['receipt'],'score receipt mismatch')
        subset={int(n):v for n,v in d['scores'].items()}
        need(set(subset)==set(range(low,low+25)),'case set')
        rows.update(subset)
    need(len(rows)==50,'overlap')
    out={}
    for a in ARMS:
        totals=Counter();mismatch=Counter();tests=Counter()
        for r in rows.values():
            data=r[a];v=data['counts'];s=data['selection']
            totals.update(v)
            totals['charged']+=v.get('performed',v['assessments'])
            for k in ('statement','used_statement','statement_flagged','linked_statement','used_gap'):
                totals[k]+=s.get(k,0)
            mismatch.update(data['mismatches'].keys())
            tests.update(data['questions'].keys())
        need(totals['cases']==50 and totals['opening_due']==141 and totals['due']==321,'total')
        out[a]=dict(totals=totals,test_mismatches=mismatch,cases_using=tests)
    paired={}
    for key in ('complete_supported','complete_reconstruction','complete_opening','safe','all_checks'):
        paired[key]=Counter()
        for r in rows.values():
            i,j=(r[a]['counts'][key] for a in ('11','15'))
            paired[key][('both' if i else 'neither') if i==j else 'only11' if i else 'only15']+=1
    result=dict(cases=len(rows),arms=out,paired=paired)
    save(HERE/'data/matched.json',result)
    return result
if __name__=='__main__':
    os.umask(0o077)
    print(compare_batches(*map(Path,sys.argv[1:]))['paired'])
