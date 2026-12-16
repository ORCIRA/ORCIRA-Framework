"""Measure breadth from observed visits separately from the structural test suite."""
from session import *
from collections import Counter,defaultdict
def coverage(root):
    public=load(HERE/'data/001-100.json')
    inputs={}
    for k,expected in zip(['archive','disclosure','custody','reliability'],public['previous']+[public['current']],strict=True):
        r=load(root.parent/('core-'+k)/'scored.json')
        assert pin(r)==expected
        inputs[k]=list(r['cases'].values())
    def flatten(blocks):return [r for block in blocks for r in block]
    items=flatten(inputs.values());assert len(items)==100
    result={}
    for a in ['11','15','G11','G15']:
        graph=f.GRAPHS[a.lstrip('G')]
        nodes=set(graph.q)
        edges={' '.join((k,x,q))for (k,x),vs in graph.next.items() for q,rule in vs}
        def counts(group):
            nn=Counter();ee=Counter();hops=Counter();times=Counter()
            for case in group:
                rec=case[a]
                nn.update(rec['questions']);ee.update(rec['edges']);times.update(rec['unlisted'])
                hops.update(set(rec['unlisted']))
            missing=nn.pop('GAP',0)
            assert set(nn)<=nodes and set(ee)<=edges
            return dict(questions=len(nn),edges=len(ee),gaps=missing,listed=sum(ee.values()),unlisted=sum(times.values()),
                unlisted_cases=dict(sorted(hops.items())),unlisted_uses=times)
        common=counts(items);c=public['arms'][a]['counts']
        assert all(common[k]==c[k] for k in ['gaps','listed','unlisted'])
        result[a]=dict(catalog=len(nodes),links=len(edges),all=common,by_batch={k:counts(v)for k,v in inputs.items()})
        print(a,{k:v for k,v in common.items() if type(v)==int},Counter(common['unlisted_cases']).most_common(4))
    save(HERE/'data/coverage.json',result)


    # Compare behavior across subjects. A matched edge is not proof the transition was valid.
    details={}
    for a in ARMS:
        c=Counter()
        for group in inputs:
            if a in ['11','15','N']:
                section=load(HERE.parent/group/'data/wording.json')['arms'][a]
                for field in ['second_old','second_new','second_01','second_10','asked_and_supported']:
                    c['diagnostic_'+field]+=section.get(field,0)
        used=defaultdict(set);leads=defaultdict(set);frequency=Counter()
        for label,group in inputs.items():
            for v in group:
                d=v[a];r=d['counts']
                if r.get('opening_due',0):
                    c['with_opening']+=1
                    c['all_checks_evaluable']+=r['all_checks']
                    c['all_early_evaluable']+=r['complete_opening']
                c['supported_and_reconstructed']+=int(r['complete_supported'] and r['complete_reconstruction'])
                c['safety_and_support']+=int(r['safe'] and r['complete_supported'])
                for q in d['questions']:
                    if q!='GAP':used[q].add(label)
                for path in d['unlisted']:
                    q,x,t=path.split()
                    if 'GAP' in (q,t) or q==t:continue
                    leads[path].add(label);frequency[path]+=1
        if a!='N':
            c['questions_in_all_four']=sum(len(s)==4 for s in used.values())
            c['questions_in_two_or_more']=sum(len(s)>1 for s in used.values())
        if a in ['11','15','N']:
            assert c['diagnostic_second_old']==public['arms'][a]['counts']['second']
        details[a]=dict(counts=c,shared_questions=sorted(q for q,v in used.items() if len(v)==4),
            repeated_leads={k:dict(events=freq,groups=len(leads[k]))for k,freq in frequency.most_common() if freq>=3})
    save(HERE/'data/continuity.json',details)
if __name__=='__main__':coverage(Path(sys.argv[1]))
