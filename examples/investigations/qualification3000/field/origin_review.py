"""Reconcile the remaining origin concerns by exact packet digest without exposing the answer keys."""
from field import *
from itertools import combinations
sys.path.insert(0,str(HERE.parent/'reconciliation'))
import history16 as h
sys.path.insert(0,str(HERE.parent/'premises'))
import link_check

def history(previous,traces,needed):
    selected={}
    for w in ('reserve','elicitation','scope','emergence','discovery','boundaries','continuity','origins','distinction'):
        path=previous/f'core-3000-{w}-local'
        packets=h.f.cases(path) if w=='distinction' else load(path/'proposals.json')
        for p in packets.values():
            u=h.ident(p)
            if u in needed:
                need(u not in selected and traces[u]['status'] in ('excluded','reopened'),'historical identity')
                selected[u]=p
    need(set(selected)==needed,'missing disputed historical record')
    return selected

def view(row,split=None):
    obs=[s['text'] for s in row['sources'].values()]
    changes=[s['text'] for s in row['updates']]
    intro=[row['org'],row['day'],row['interval'],row['alert'],row['mechanism']]
    if split is not None:
        # Complementary views of one packet with a common first observation.
        intro=intro[:3]+[intro[3+split]]
        obs=[obs[0]]+obs[1+split::2]
        changes=changes[split::2]
    return ' / '.join(intro)+'\n'+'\n'.join('Observation / '+s for s in obs)+'\n'+'\n'.join('Correction / '+s for s in changes)

def prepare(folder,root,seal,prev,early):
    adjudicated=load(folder/'rulings.json')
    need(digest((folder/'rulings.json').read_bytes())==load(HERE/'data/hold-rulings.json')['receipt'],'dispute record')
    trace=load(prev/'trace.json');bank=load(prev/'updated.json')
    need(pin(trace)==load(HERE.parent/'reconciliation/data/history.json')['trace'],'trace drift')
    record=records(seal)
    ix={r['event']:int(n) for n,r in adjudicated['decisions'].items()}
    source={ix[r['event']]:r for r in trace.values()}
    need(all(h.ident(record[n])==r['evidence'] for n,r in source.items()),'opening identity')
    prs=defaultdict(list);clusters=defaultdict(list)
    for n,r in source.items():
        for packet in r['alerts']:prs[n].append((n,packet))
        if r['component']:clusters[r['component']].append(n)
    need(sum(map(len,prs.values()))==22,'history size')
    prior=history(prev.parent,bank['snapshots'],{z for pairs in prs.values() for _,z in pairs})
    for members in clusters.values():
        for n,m in combinations(sorted(members),2):prs[n].append((n,m))
    review={n for pairs in prs.values() for pair in pairs for n in pair if isinstance(n,int)}
    active={int(n) for n,x in adjudicated['decisions'].items() if set(x['holds'])&{'historical link','possible common origin'}}
    need(review==active and len(review)==20,'origin scope')
    panels={f'K{i}':[] for i in range(1,6)}
    for n,pairs in sorted(prs.items(),key=lambda p:(-len(p[1]),pin(p[0]))):
        lanes=sorted(panels,key=lambda k:(len(panels[k]),pin([n,k])))
        for lane,pair in zip(lanes,pairs,strict=False):panels[lane].append(pair)
    controls=sorted(set(record)-review,key=lambda n:pin(['split',n]))
    assignments={}
    for lane,pairs in panels.items():
        ids=[n for pair in pairs for n in pair if isinstance(n,int)]
        need(len(ids)==len(set(ids)) and len(pairs)==5,'unbalanced panel')
        c=controls.pop()
        pairs.append((c,c))
        work={};parts=[]
        for pair in sorted(pairs,key=lambda t:pin([lane,t])):
            n,m=pair
            captures=[view(record[n],0),view(record[m],1)] if n==m else [view(record[n]),view(record[m] if isinstance(m,int) else prior[m])]
            tag=pin(['origin14',lane,n,m])[:10]
            if int(tag,16)%2:captures.reverse()
            parts.append('Pair '+tag+'\nA / '+captures[0]+'\nB / '+captures[1])
            work[tag]=pair
        assignments[lane]=work
        save(folder/lane/'sizes.json',list(work));save(folder/lane/'evidence.txt',('\n\n'.join(parts)+'\n').encode())
        for a,b in [('LINKAGE.md','LINKAGE.md'),('link_check.py','check.py')]:
            save(folder/lane/b,(HERE.parent/'premises'/a).read_bytes())
    save(folder/'origins.json',dict(work=assignments,files={n:digest((HERE/n).read_bytes()) for n in ['origin_review.py','ORIGIN.md']}))
    return assignments,adjudicated['decisions'],review

def resolve(folder,root,seal,prev,early):
    tasks,prior,flagged=prepare(folder,root,seal,prev,early)
    assigned=defaultdict(list);out=defaultdict(Counter);receipts={};controls=[]
    for lane,batch in tasks.items():
        grades=link_check.parse(folder/lane)
        need(set(grades)==set(batch),'pair missing')
        receipts[lane]=digest((folder/lane/'decisions.txt').read_bytes())
        for code,(n,m) in batch.items():
            g=grades[code]
            if n==m:controls.append(g.startswith('ss'));continue
            out['opening' if isinstance(m,int) else 'historical'][g]+=1
            assigned[n].append(g)
            if isinstance(m,int):assigned[m].append(g)
    need(set(assigned)==flagged and len(controls)==5,'coverage')
    results=Counter()
    for t,row in prior.items():
        n=int(t);holds=set(row['holds'])
        if n in flagged and all(controls) and set(assigned[n])=={'ddd'}:
            results['cleared_origin']+=1
            holds-={'historical link','possible common origin'}
            if not holds:results['newly_eligible_origin']+=1
        row['holds']=sorted(holds)
        results['held' if holds else 'eligible']+=1
        if holds:
            key=bool(holds&{'answer','unresolved'})
            source=bool(holds-{'answer','unresolved'})
            results['both' if key and source else 'reference_only' if key else 'origin_only']+=1
    frozen=dict(receipts=receipts,decisions=prior)
    save(folder/'eligibility-v2.json',frozen)
    scores=load(root/'scores/001-100.json')['rows']
    need(pin({int(k):v for k,v in scores.items()})==load(HERE/'data/001-100.json')['raw'],'score drift')
    groups={key:{a:Counter() for a in ARMS} for key in ('eligible','held')}
    for n,row in prior.items():
        for a in ARMS:groups['held' if row['holds'] else 'eligible'][a].update(scores[n][a]['counts'])
    report=dict(controls=sum(controls),pairs=out,cases=results,groups=groups,receipt=pin(frozen),additional_trials=0,amended=0)
    save(HERE/'data/eligibility-v2.json',report)
    print(sum(controls),out,results)
if __name__=='__main__':
    os.umask(0o077)
    args=list(map(Path,sys.argv[2:]))
    if sys.argv[1]=='issue':print({k:len(v) for k,v in prepare(*args)[0].items()})
    if sys.argv[1]=='verify':resolve(*args)
