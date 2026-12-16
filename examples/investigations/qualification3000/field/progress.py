from field import *
def status(root,rows):
    events=allocation(rows)
    trials=defaultdict(dict);counts=Counter()
    for path in sorted((root/'logs').iterdir()):
        info=events[path.name]
        r=Run(info,rows);rebuild(path,r)
        s=len(r.stages)
        for code,n in info['codes'].items():
            if s:trials[n][r.arm]=s==5 or s>=3 and code!=r.changed
            counts[STAGES[s]]+=1
    return dict(attempted=len(trials),both_started=sum(all(a in t for a in ('11','12')) for t in trials.values()),
       both_submitted=sum(all(t.get(a) for a in ('11','12')) for t in trials.values()),
       all_submitted=sum(all(t.get(a) for a in ARMS) for t in trials.values()),
       stages=counts)
if __name__=='__main__':
    print(status(Path(sys.argv[1]),records(Path(sys.argv[2]))))
