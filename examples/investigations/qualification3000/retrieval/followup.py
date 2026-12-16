"""Examine missed required answers and safety flags without exposing case material."""
from stage import *
def followup(root):
    rows=verify(root)
    data=load(HERE/'data/126-150.json')
    counts=defaultdict(Counter);by_question=defaultdict(Counter);misses=defaultdict(set)
    for b in BLOCKS:
        mapping,runs=project(root,rows,b)
        folder=root/f'R{b}'
        marks={mapping[k]:v for k,v in grade_check.parse(folder).items()}
        new={mapping[k]:v for k,v in grade_check.parse(folder,True).items()}
        for n,arms in runs.items():
            for a,(plans,states) in arms.items():
                late=new[n,a,0]
                for i,state in enumerate(states):
                    x,y,z,firm,scope,mis,fail,_=marks[n,a,i]
                    for reason,lst in [('definite',firm),('drift',scope),('fit',mis)]:
                        for j in lst:by_question[a+'_'+reason][state[j]['q']]+=1
                    for j,t in enumerate(z):
                        if t!='-':continue
                        misses[a].add((n,j));c=counts[a]
                        c['total']+=1
                        c['later']+=int(rows[n]['claims'][j]['opening']=='e')
                        c['revisions']+=int(i!=0)
                        c['planned']+=int(y[j])
                        c['added_after_requests']+=int(late[j])
                        c['not_listed_after_either']+=int(y[j]=='0' and late[j]=='0')
                        c['after_correction_with_prior_answer']+=int(i>0 and marks[n,a,i-1][2][j]!='-')
    for a in ARMS:
        counts[a]['unique_omissions']=len(misses[a])
        c=data['arms'][a]['counts']
        need(c['missing']==counts[a]['total'],'missing answers')
        for reason,measure in [('definite','unsupported'),('drift','scope_shifts'),('fit','mismatches')]:
            need(c[measure]==sum(by_question[a+'_'+reason].values()),'failure counts')
    out=dict(omitted=counts,flags=by_question,common_omissions=len(misses['11']&misses['15']))
    save(HERE/'data/followup.json',out)
    return out
if __name__=='__main__':
    os.umask(0o077)
    data=followup(Path(sys.argv[1]))
    print('common omissions',data['common_omissions'])
    for a in ('11','15'):print(a,dict(data['omitted'][a]))
