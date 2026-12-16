from frozen import *
from delta_check import judge

def screen(d,setup):
    original=frozen(d,'PQ')['Q']
    current={}
    for lane,items in batch.roster(original,'Q'):
        current.update(batch.plans(d/lane))
    changed={k for k in current if current[k]!=original[k]}
    require(len(changed)==17 and sum(map(len,current.values()))==586,'delta set')
    final=read(d/'scope-final.json')
    a=batch.alerts(d)
    votes=[]
    for name in ('G1','G2'):
        group=d/name
        view=[]
        for k in sorted(changed,key=lambda k:commit([name,'delta',k])):
            shown=sorted(current[k],key=lambda v:commit([name,k,v]))
            view.append('\n'.join(['@@ '+batch.opening(k,a[k]),'Scope',*final[k]['issues'],'Possible questions',*shown]))
        send(group,{'prompts.txt':'\n\n'.join(view)+'\n',**{x:(HERE/x).read_text() for x in ('DELTA.md','delta_check.py')}},setup)
        if not setup:votes.append(judge(group))
    if setup:return
    flagged={k for k in changed if any(v[k]['label']!='clear' for v in votes)}
    return changed,flagged,votes

if __name__=='__main__':
    os.umask(0o077)
    d=Path(sys.argv[2])
    if sys.argv[1]=='issue':screen(d,True)
    else:
        changed,flagged,votes=screen(d,False)
        lock(d/'delta.json',votes,sys.argv[1]=='lock')
        print(len(changed),'rechecked',len(flagged),'concerns')
