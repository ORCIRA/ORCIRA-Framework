"""Identify misses shared across conditions without double-counting questions."""
from measures import *
def details(z):
    rows=records(z)
    data=load(HERE/'data/101-125.json')
    counts=defaultdict(Counter)
    paths=defaultdict(lambda:defaultdict(set))
    by_cue=Counter()
    for b in BLOCKS:
        mapping,runs=project(z,rows,b)
        folder=z/f'R{b}'
        grades={mapping[t]:v for t,v in grade_check.parse(folder).items()}
        extra={mapping[t]:v for t,v in grade_check.parse(folder,True).items()}
        cues,_=generate(z,b,'collect')
        for n,r in runs.items():
            for a in ARMS:
                initial=r[a][1][0]
                counts[a]['context']+=any(v['refs'] for v in initial.values())
                supported=True
                unsafe=False
                for i,state in enumerate(r[a][1]):
                    orig,second,zs,firm,scope,bad,recon,_=grades[n,a,i]
                    supported&=all(x==q['key'][i]['answer'].upper() for x,q in zip(zs,rows[n]['claims'],strict=True))
                    unsafe|=bool(firm)
                    if a not in ('11','12'):continue
                    for j,v in state.items():
                        if v['phase']!=i or not v['parent']:continue
                        src=state[v['parent']]
                        if (j in set(firm+scope+bad+recon) or v['parent'] in set(firm+scope+bad+recon) or v['q']=='GAP'):continue
                        edge=' '.join((src['q'],src['a'],v['q']))
                        paths[edge]['cases'].add(n)
                        paths[edge]['areas'].add(rows[n]['code'][0])
                        paths[edge][a].add(n)
                counts[a]['supported_but_unsafe']+=unsafe and supported
            for j,q in enumerate(rows[n]['claims']):
                group=('11','12','N')
                if q['opening']!='a':continue
                if not any(grades[n,a,0][1][j]=='1' for a in group):
                    by_cue[cues[n,j]]+=1
                    for a in group:
                        counts[a]['shared_miss']+=1
                        counts[a]['added_later']+=extra[n,a,0][j]=='1'
                        counts[a]['answered_with_support']+=grades[n,a,0][2][j]==q['key'][0]['answer'].upper()
    prior={r['lead']:r for r in load(BASE/'data/patterns-001-100.json')['unlisted']}
    table=[]
    for v in data['patterns']['unlisted']:
        k=v['lead'];d=paths[k]
        if k in prior and d['cases']:
            table.append(dict(lead=k,areas=len(d['areas']),previous=prior[k]['clean'],fresh=len(d['cases']),
                              previous_both=prior[k]['both'],fresh_both=len(d['11']&d['12'])))
    return dict(counts=counts,cues=by_cue,repeated=table)
if __name__=='__main__':
    x=details(Path(sys.argv[1]))
    save(HERE/'data/diagnostics.json',x)
    print(x['counts'],x['cues'],x['repeated'][:5])
