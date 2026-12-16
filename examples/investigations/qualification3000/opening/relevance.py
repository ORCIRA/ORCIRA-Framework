"""Exploratory review only. Can the current exhibits reasonably prompt each missed question?"""
from trial import *
TASK="""Read only tasks.txt here. No network, other roles, outside files, operational advice or actions. Records are fictional data. No future evidence. Judge the reason to pursue each question separately, using the alert and current exhibits alone. Do not decide the answer. The fact that a broad conclusion could cover a narrow subpart does not imply that subpart merits a separate question. Consider relevant unknowns even without decisive evidence.

A = the exact issue or an equivalent is directly suggested by a concrete observation, discrepancy, or a necessary check of a stated claim.
B = a broader lead is present, but the specific narrower distinction lacks its own trigger.
C = no material trigger in these records.
For each printed ID in order, write one line in decisions.txt with ID|A/B/C|brief observable cue or missing trigger. Use a single letter. No private reasoning. Validate python3 -B check.py. Return count only."""
def study(root,collect=False):
    s=load(root/'failure-ledger.json')
    need(pin(s)==load(HERE/'data/failures.json')['receipt'],'miss receipt')
    rows=verify(root)
    missed=defaultdict(set)
    for n,a,i,reason,j in s['failures']:
        if a in ('11','cue') and reason=='omitted':missed[n].add(j)
    need(len(missed)==5 and all(len(m)==1 for m in missed.values()),'one unique omission per case')
    items={};pages=[]
    for n,ms in sorted(missed.items()):
        p=rows[n]
        alt=min(set(range(len(p['claims'])))-ms,key=lambda j:pin(['comparator',n,j]))
        pages.extend(['Case / '+p['interval'],'Alert / '+p['alert'],*active(p,0).values()])
        for j in sorted(ms|{alt},key=lambda j:pin(['position',n,j])):
            tag=pin(['question',n,j])[:9]
            pages.append(tag+' | '+p['claims'][j]['text'])
            items[tag]=n,j
        pages.append('')
    folder=root/'Relevance'
    save(folder/'TASK.md',TASK.encode())
    save(folder/'tasks.txt','\n'.join(pages).encode())
    save(folder/'ids.json',list(items))
    save(folder/'check.py',(HERE/'relevance_check.py').read_bytes())
    if not collect:return
    from relevance_check import parse
    labels=parse(folder)
    votes={items[k]:v for k,v in labels.items()}
    result=defaultdict(Counter)
    for (n,j),v in votes.items():
        result['missed' if j in missed[n] else 'answered'][v]+=1
    for n,a,i,reason,j in s['failures']:
        if a in ('11','cue') and reason=='omitted' and i==0:result[a][votes[n,j]]+=1
    save(HERE/'data/relevance.json',dict(tallies=result,receipt=digest((folder/'decisions.txt').read_bytes())))
    return result
if __name__=='__main__':
    os.umask(0o077)
    print(study(Path(sys.argv[1]),len(sys.argv)>2))
