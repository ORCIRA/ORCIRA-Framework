from field import *
import grade_check

def snapshot(root,rows,spec,lane):
    run=Run(spec[lane],rows);path=root/'logs'/lane
    chain='';views=[];commands=[]
    for raw in path.read_bytes().splitlines():
        event=json.loads(raw)
        args=event['args'];commands.append(args[0])
        need(event['previous']==chain and pin(run.execute(args,event['text']))==event['reply'],'replay mismatch')
        chain=pin(event)
        if args[0] in ('report','update'):views.append(run.current)
    need(len(views)==3 and len(run.stages)==5,'unfinished lane '+lane)
    plans=[{c:q for c,*q in lines(t)} for t in [*run.stages[:2],run.extra]]
    return run,plans,views,commands

def batch(root,rows,block):
    spec=allocation(rows)
    need(load(root/'assignments.json')==spec,'assignment drift')
    lanes=[k for k in spec if int(k[1:3])==block]
    need(len(lanes)==len(ARMS),'block')
    runs=defaultdict(dict)
    for lane in lanes:
        run,plans,views,commands=snapshot(root,rows,spec,lane)
        for tag,key in spec[lane]['codes'].items():
            stages=[v[tag] for v in views] if tag==run.changed else [views[0][tag]]
            runs[key][run.arm]=([p[tag] for p in plans],stages)
    return runs

def project(root,rows,block):
    runs=batch(root,rows,block)
    pages=[];spec=[];links={}
    for k,arms in sorted(runs.items()):
        p=rows[k]
        pages.append('New case / '+p['org']+' / '+p['day']+' '+p['interval']+' UTC\nAlert / '+p['alert']+
             '\n'+ '\n'.join(str(j)+'. '+q['text'] for j,q in enumerate(p['claims'],1)))
        order=sorted(arms,key=lambda arm:pin(['blind',k,arm]))
        for phase in range(len(arms[order[0]][1])):
            prefix='Initial' if not phase else 'Replaces '+p['updates'][phase-1]['withdraws']+' with '+p['updates'][phase-1]['id']
            pages.append(prefix+' / Complete current evidence\n'+'\n'.join(s+' '+t for s,t in active(p,phase).items()))
            for arm in order:
                plans,states=arms[arm];report=states[phase]
                code=pin(['run',arm,k,phase])[:9]
                alias=pin(['blind',k,arm])[:6]
                marks=['Run '+code+' / history '+alias]
                if not phase:
                    marks.extend(label+' / '+' / '.join(v) for label,v in zip(['Opening','Second','New after records'],plans))
                for i,r in report.items():
                    g=GRAPHS.get(arm.lstrip('G'))
                    title=(g.q[r['q']]['prompt'] if g and r['q'] in g.q else r['q'])
                    marks.append(f"{i}. {r['claim']} / {r['a']} / {r['refs']} / uses {r['uses']} / via {r['parent']} / assessed at {r['phase']} / {r['basis']} / {r['reopen']} / Test: {title}")
                pages.append('\n'.join(marks))
                links[code]=(k,arm,phase)
                spec.append((code,alias,len(p['claims']),list(report),[i for i,r in report.items() if r['a']!='u']))
    need(len(links)==len(spec)==7*len(ARMS),'exports missing')
    folder=root/f'R{block:02}'
    for name,value in [('CHECK.md',(Path(__file__).resolve().parent/'CHECK.md').read_bytes()),('check.py',(HERE/'grade_check.py').read_bytes()),
           ('sizes.json',spec),('review.txt',('\n\n'.join(pages)+'\n').encode())]:save(folder/name,value)
    return links,runs
if __name__=='__main__':
    os.umask(0o077)
    root,seal=map(Path,sys.argv[1:3])
    for x in sys.argv[3:]:
        print(x,len(project(root,records(seal),int(x))[0]))
