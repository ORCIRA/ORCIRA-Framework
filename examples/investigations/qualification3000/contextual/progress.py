"""Show only aggregate progress. Issue a blinded export only after all five locks."""
from trial import *
def check(root):
    rows=verify(root)
    slots=f.allocation(rows)
    groups=defaultdict(dict);opened=set();done=defaultdict(set)
    selections=defaultdict(Counter)
    for path in sorted((root/'logs').iterdir()):
        info=slots[path.name];run=Trial(info,rows);f.rebuild(path,run)
        ids=set(info['codes'].values())
        if run.stages:opened|=ids
        if len(run.stages)==5:done[run.arm]|=ids
        if len(run.picks)==2:
            for c,n in info['codes'].items():
                first,third=run.picks
                chosen=set(first[c]+third[c])
                t=selections[run.arm];t['cases']+=1
                t['first']+=len(lines(run.stages[0])[list(run.ps).index(c)])-1
                t['second']+=len(lines(run.stages[1])[list(run.ps).index(c)])-1
                for q in rows[n]['claims']:
                    t['due']+=1
                    t['covered']+=any(set(k)<=chosen for k in q['key'][0]['sources'])
        status=str(len(run.stages)) if len(run.stages)!=2 else ('+' if run.extra else '2' if not run.picks else 'X' if len(run.picks)==2 else 'F')
        groups[path.name[1:3]][path.name[-1]]=status
    for k,v in groups.items():
        s=''.join(v.get(str(i),'-') for i in range(1,8))
        p=root/('R'+k)
        if s=='5555555' and not p.exists():print('ready',k,len(project(root,rows,int(k))[0]))
        print(k,s,'graded' if (p/'grades.txt').exists() and len((p/'grades.txt').read_text().splitlines())==49 else 'review' if p.exists() else '')
    print('started',len(opened),'paired',len(done['11']&done['15']&done['cue']),'all',len(set.intersection(*(done[a] for a in ARMS))))
    common=min((selections[a]['cases'] for a in ARMS))
    if common and all(v['cases']==common for v in selections.values()):
        for a in ARMS:
            print(a,[selections[a][k] for k in ('cases','first','second','covered','due')])
if __name__=='__main__':check(Path(sys.argv[1]))
