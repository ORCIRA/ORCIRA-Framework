"""One masked packet per material reference disagreement. Keep original grades."""
from trial import *

def create(root,n,phase):
    rows=verify(root)
    packet=rows[n];obs=active(packet,phase)
    folder=root/f'Material{n}_{phase}'
    labels=[];view=['Packet / '+packet['day']+' '+packet['interval']+' UTC']
    view.extend(k+' '+v for k,v in obs.items())
    for j,q in enumerate(packet['claims']):
        tag=pin(['arbitrate',n,phase,j])[:9]
        labels.append([tag,sorted(obs)])
        view.append(tag+' | '+q['text'])
    save(folder/'KEY.md',reference.TASK.encode())
    save(folder/'check.py',(X/'key_check.py').read_bytes())
    save(folder/'exhibits.txt','\n'.join(view).encode())
    save(folder/'sizes.json',labels)
    return folder,labels

def review_packets(root,rows,issues):
    report=Counter();pins={};results={}
    for n,i in sorted({(n,i) for n,i,j in issues}):
        folder,labels=create(root,n,i)
        votes=reference.key_check.parse(folder)
        pins[folder.name]=digest((folder/'key.txt').read_bytes())
        report['packets']+=1
        for j,(tag,_) in enumerate(labels):
            key=rows[n]['claims'][j]['key'][i]['answer']
            rated=votes[tag][0]
            if (n,i,j) in issues:
                report['disagreements']+=1
                report['agrees_with_key']+=rated==key
                report['agrees_with_report']+=rated.upper() in issues[n,i,j]
                results[n,i,j]=rated
            elif rated!=key: report['other_differences']+=1
    save(root/'locked/referees.json',pins)
    return dict(report,receipt=pin(pins)),results
if __name__=='__main__':
    os.umask(0o077)
    create(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))

def sensitivity(root,rows,issues,totals):
    from alternative import project_alternative
    (n,i,j),sub=project_alternative(root,True)
    need(i==0,'initial alternative')
    b=(n+4)//5
    packets=rows[n]
    _,keys=reference.generate(root,b,'collect')
    preferred=set(keys[n,i,j][1])
    from compare import metrics
    picks=metrics.choices(root,rows,b)
    report,results=review_packets(root,rows,issues)
    views={}
    for a in ARMS:
        first,selected=picks[n,a]
        q=packets['claims'][j]
        add=lambda refs:int(sub['accepted'] and preferred<=refs and not metrics.supported(q,refs))
        views[a]=dict(extra_two=add(first),extra_selected=add(selected),
                    alternate_supported=totals[a]['counts']['supported'])
    for (case,phase,j),verdict in results.items():
        if verdict=='h':continue
        base=rows[case]['claims'][j]['key'][phase]['answer']
        b=(case+4)//5
        mapping,_=project(root,rows,b)
        labels=grade_check.parse(root/f'R{b}')
        for tag,(k,a,p) in mapping.items():
            if (case,phase)!=(k,p):continue
            value=labels[tag][2][j]
            views[a]['alternate_supported']+=int(value==verdict.upper())-int(value==base.upper())
    return dict(reference=report,subset=sub,arms=views),set() if sub['accepted'] else {n}
