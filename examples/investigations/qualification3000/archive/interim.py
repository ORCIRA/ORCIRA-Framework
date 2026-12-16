"""Account for opened alerts, historical answers and stress-test followups separately."""
from run import *
def status(root,rows):
    started=set();complete={a:set() for a in ARMS}
    roster=allocate(rows)
    for b in BLOCKS:
        seq=[]
        for j in range(1,6):
            lane=f'W{b}{j}';path=root/'logs'/lane
            if not path.is_file():seq.append('-');continue
            info=roster[lane];run=trial.Trial(info,rows)
            chain,events=f.rebuild(path,run)
            if events:started.update(info['codes'].values())
            if len(run.stages)==5:complete[run.arm].update(info['codes'].values())
            seq.append(str(len(run.stages)) if len(run.stages)!=2 else ('+' if run.extra else '2FX'[len(run.picks)]))
        folder=root/f'R{b}'
        if seq==['5']*5:check_review(root,rows,b)
        print(b,''.join(seq),len((folder/'grades.txt').read_text().splitlines()) if (folder/'grades.txt').exists() else 'ready' if folder.exists() else '')
    done=set.intersection(*complete.values())
    print('opened',len(started),'complete',len(done),'condition reports',sum(map(len,complete.values())))
    if len(done)==25:
        reports={}
        for b in BLOCKS:
            links,runs=check_review(root,rows,b)
            reports.update(runs)
        save(root/'reports.json',reports)
if __name__=='__main__':
    root=Path(sys.argv[1])
    status(root,setup(root))
