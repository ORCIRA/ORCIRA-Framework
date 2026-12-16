from core16 import *
import compare_check

def mixed(first,prev):
    pool=read(prev/'provisional.json')
    need(commit(pool)==f.current(prev/'final.json')['reserve'],'pool drift')
    allcases={**first,**pool}
    need(len(allcases)==121,'active case count')
    controls={}
    for j,k in enumerate(sorted(allcases,key=lambda k:rank('projection',k))[:6]):
        control='duplicate'+str(j)
        controls[control]=k
        allcases[control]=dict(allcases[k],org='Project '+rank('replacement',k)[:6],mechanism='')
    return allcases,controls

def partition(accounts,group):
    order=sorted(accounts,key=lambda k:rank(group,'pair sequence',k))
    n=len(order)
    need(n%2==1,'odd comparison schedule')
    return {k:[order[(i+j)%n] for j in range(1,1+n//2)] for i,k in enumerate(order)}

def send(root,first,prev,issue=False):
    accounts,controls=mixed(first,prev)
    panels={}
    for group in 'CD':
        schedule=partition(accounts,group)
        ranks=sorted(accounts,key=lambda k:rank('reader group',group,k))
        for j in range(5):
            lane=group+str(j+1)
            alias={k:rank('local',lane,k)[:6] for k in accounts}
            need(len(set(alias.values()))==127,'code collision')
            index=[];profiles={}
            for k in sorted(accounts,key=lambda k:rank('index',lane,k)):
                p=accounts[k];m=p['mechanism'] if int(rank('short',lane,k)[0],16)>3 else ''
                tests=' / '.join(q['text'] for q in p['claims'])
                title=p['org']+' '+p['day']+' '+p['interval']+' / '+p['alert']+(' / '+m if m else '')
                index.append(alias[k]+' '+title+'\nTests / '+tests)
                profiles[alias[k]]=title+'\nTests / '+tests+'\n'+'\n'.join(text_packet(p)['records'])
            lines=[];blocks={}
            for k in ranks[j::5]:
                lines.append('## '+alias[k]+'\n'+profiles[alias[k]])
                peers=sorted(schedule[k],key=lambda v:rank('block',lane,k,v))
                for i in range(7):
                    tag=rank(lane,'block id',i,k)[:10]
                    group9=peers[9*i:9*i+9]
                    need(len(group9)==9 and tag not in blocks,'block size')
                    lines.append('Block '+tag+' '+' '.join(str(x)+'='+alias[t] for x,t in enumerate(group9,1)))
                    blocks[tag]=[tuple(sorted([k,t])) for t in group9]
            for name,body in [('COMPARE.md',(HERE/'COMPARE.md').read_bytes()),('check.py',(HERE/'compare_check.py').read_bytes()),
                ('index.txt','\n\n'.join(index)+'\n'),('records.json',encoded(profiles)),('anchors.txt','\n'.join(lines)+'\n')]:
                put(root,lane,name,body,issue)
            panels[lane]=blocks
    return panels

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[1:])
    print({k:len(v) for k,v in send(root,keys(prev,args),prev,True).items()})
