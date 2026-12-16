"""Cross-reference explicit contradictions to earlier adjudication without changing the key."""
from roster import *
def reconcile(root,seal,prev,early,first,last):
    roster(seal,prev,early)
    rows=load(seal/'stage-100.canonical.json')['register']
    codes={v['event']:k for k,v in load(prev/'trace.json').items()}
    prior={tuple(v['key']):v for v in load(early/'assessments.json')}
    label=f'{first:03}-{last:03}'
    archived=load(root/'scores'/(label+'.json'))['rows']
    need(pin({int(k):v for k,v in archived.items()})==load(HERE/'data'/(label+'.json'))['raw'],'private result changed')
    concerns=defaultdict(dict);support=defaultdict(dict);stats=defaultdict(Counter)
    for n,arms in archived.items():
        for a,v in arms.items():
            for i,j,gold,reply,held in v['issues']:
                if reply=='-':continue
                z=(codes[rows[int(n)-1]['event']],i,j)
                if gold==reply.lower():
                    support[z][a]=reply
                    stats[a]['evidence_only']+=1
                    continue
                past=prior.get(z,{})
                suggestion=past.get('proposal',{}).get('suggested')
                agrees=bool(suggestion and past['action']=='answer' and suggestion['answer']==reply.lower())
                concerns[z][a]=dict(gold=gold,observed=reply,flagged=held,earlier=agrees)
                stats[a]['contradictions']+=1
                stats[a]['earlier_alternative_supported']+=int(agrees and reply.isupper())
    queue=[dict(position=z,findings=vv) for z,vv in sorted(concerns.items())]
    record=dict(positions=len(queue),evidence_only=len(support),arm=stats,
                prior_backed=sum(any(v['earlier'] for v in p['findings'].values()) for p in queue),
                new_or_unresolved=sum(not all(v['earlier'] for v in p['findings'].values()) for p in queue),
                queue=pin(queue),changed=0)
    save(root/'conflicts'/(label+'.json'),queue)
    save(HERE/'data'/('conflicts-'+label+'.json'),record)
    return record
if __name__=='__main__':
    os.umask(0o077)
    print(reconcile(*map(Path,sys.argv[1:5]),*map(int,sys.argv[5:])))
