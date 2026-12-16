"""Diagnostic breakdown by stage, case and reporting cap. Do not infer cause."""
from workshop import *
from collections import Counter,defaultdict
def totals(root):
    raw=load(root/'scored.json')
    assert pin(raw)==load(HERE/'data/scores.json')['receipt']
    cases=raw['cases'];reports=load(root/'reports.json');result={}
    for a in ARMS:
        buckets=defaultdict(Counter)
        byblock=defaultdict(Counter)
        for n,record in cases.items():
            m=record[a];c=Counter(m['counts'])
            first=reports[n][a][1][0]
            size=len(first)
            item=dict(cases=1,initial_findings=size,initial_due=m['initial']['due'],
                remaining_rows=14-size,initial_missing=m['initial']['missing'],initial_supported=m['initial']['supported'],
                revisions=c['assessments']-size,work=c['work_total'],full_support=c['complete_supported'],
                complete_reconstruction=c['complete_reconstruction'],complete=c['all_checks'],safety=c['safe'])
            buckets['all'].update(item)
            buckets['at_cap' if size==14 else 'below_cap'].update(item)
            byblock[(int(n)+4)//5].update(item)
        result[a]=dict(by_group=byblock,by_size=buckets)
    for a in ('11','17'):
        comp={}
        for grp in ('all',*BLOCKS):
            field='by_size'if grp=='all'else 'by_group'
            c,g=[result[k][field][grp]for k in (a,'G'+a)]
            comp[str(grp)]=dict(work=c['work'],guided=g['work'],delta=c['work']-g['work'],
                initial_delta=c['initial_findings']-g['initial_findings'],revision_delta=c['revisions']-g['revisions'],
                above_limit=max(0,c['work']-5*g['work']//4))
        result[a]['comparison']=comp
    save(HERE/'data/effort.json',result)
    print('work',result['17']['comparison']['all'])
if __name__=='__main__':totals(Path(sys.argv[1]))
