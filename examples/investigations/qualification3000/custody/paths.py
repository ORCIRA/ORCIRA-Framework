"""Initial read only. Count choices of parent separately from proof requirements."""
from session import *
from collections import Counter
def measure(root):
    result={}
    for archived,folder in [(root.parent/'core-disclosure','disclosure'),(root,'custody')]:
        reports=load(archived/'reports.json')
        assert pin(reports)==load(HERE.parent/folder/'data/enrollment.json')['aggregate']
        result[folder]={}
        for a in ARMS:
            c=Counter(); events=set()
            for n,g in reports.items():
                state=g[a][1][0]
                c['cases']+=1
                c['full']+=int(len(state)==14)
                for k,r in state.items():
                    if r['q']=='overlap':c['overlap']+=1
                    if not r['parent']:continue
                    parent=state[str(r['parent'])]
                    if parent['q']=='statement' and parent['a']=='y' and r['q']=='entity-count':
                        c['checks']+=1;c[r['a']]+=1;events.add(n)
                        c['uses_parent']+=int(int(r['parent']) in r['uses'])
            c['events']=len(events)
            result[folder][a]=c
    save(HERE/'data/paths.json',result)
    for k,r in result.items():print(k,r['15'])
if __name__=='__main__':measure(Path(sys.argv[1]))
