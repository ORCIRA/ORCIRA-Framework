"""Where did the work go? Only explicit proof dependencies count as reuse."""
from paired_answers import collect
import random
from series import *

def categorize(states):
    out=Counter(cases=1)
    read=Counter()
    versions={}
    for i,state in enumerate(states):
        for n,row in state.items():
            token=n,row['phase']
            if token not in versions:
                assert i==row['phase']
                versions[token]=row
            else:
                assert versions[token]==row
            for upstream in set(row['uses']):
                used=upstream,state[upstream]['phase']
                read[used]+=1
    assert set(read)<=set(versions)
    for (n,i),v in versions.items():
        phase='initial' if i==0 else 'revision'
        role='used' if read[n,i] else 'standalone'
        out.update(['assessments',phase,role,phase+'_'+role])
        if v['a']=='u':out[role+'_unknown']+=1
        if i:
            p=states[i-1].get(n)
            kind='added' if not p else 'stable' if p['a']==v['a']else 'changed'
            out[kind]+=1
    return out

def inventory(root,records):
    rows=[]
    for end in range(125,stage(root)+1,25):
        path=root.parent/('core-evidence'if end==125 else f'core-{end}')
        dest=M if end==125 else BASE/str(end)
        # Recover integer case and finding keys for the original canonical digest.
        def restore(d):
            return {int(k):v for k,v in d.items()}if all(k.isdigit()for k in d)else d
        reports=json.loads((path/'reports.json').read_bytes(),object_hook=restore)
        assert commit(reports)==load(dest/'data/enrollment.json')['aggregate']
        for n,arms in sorted(reports.items()):
            claims,grades,counts=records[len(rows)]
            event={}
            for a,(_,states) in arms.items():
                c=categorize(states)
                assert c['assessments']==counts[a]['assessments']
                c.update(resubmission=counts[a]['extra_work'],total=counts[a]['work_total'])
                assert c['total']==c['assessments']+c['resubmission']
                supported=tuple(grades[a][i][2][j]==key['answer'].upper()
                  for j,q in enumerate(claims)for i,key in enumerate(q['key']))
                assert sum(supported)==counts[a]['supported']
                event[a]=(supported,c)
            rows.append(event)
    assert len(rows)==len(records)
    return rows

def summarize(rows):
    out={}
    for a in ('N','11','G17'):
        groups={}
        for name,selected in [('all',rows),('identical',[r for r in rows if r['17'][0]==r[a][0]])]:
            groups[name]={arm:sum((r[arm][1] for r in selected),Counter()) for arm in ('17',a)}
        out[a]=groups
    return out

def interval(rows,other,width):
    """Pair within case. Keep every event of a selected group together."""
    assert rows and len(rows)%width==0
    arms=('17',other)
    fields=('total','initial','revision')
    groups=[tuple(sum(r[a][1][k] for r in rows[i:i+width]) for a in arms for k in fields)
            for i in range(0,len(rows),width)]
    def stats(batch):
        a,b,c,d,e,f=map(sum,zip(*batch))
        n=width*len(batch)
        return a/d,(a-d)/n,(b-e)/n,(c-f)/n
    rng=random.Random(251275)
    samples=[stats(rng.choices(groups,k=len(groups)))for _ in range(5000)]
    out={}
    for k,value,values in zip(('ratio','extra_per_case','initial_extra','revision_extra'),stats(groups),zip(*samples)):
        ordered=sorted(values)
        out[k]=[round(x,4)for x in (value,ordered[124],ordered[4874])]
    return out

def answer_history(records):
    # Exposure to a correction can only reopen recorded evidence dependencies.
    # Compare against the separate required-question record, retaining all omissions.
    out={arm:Counter() for arm in ARMS}
    for claims,grades,_ in records:
        for j,q in enumerate(claims):
            if len(q['key'])==1:continue
            assert len(q['key'])==3
            for a in ARMS:
                answers=grades[a]
                assert len(answers)==3
                flags=''.join('0' if v[2][j]=='-' else '1' for v in answers)
                out[a][flags]+=1
    return out

def run(root):
    inputs=collect(root)
    records=inventory(root,inputs)
    data=loc(root)[0]/'data'
    results={'current':summarize(records[-25:]),'stage':summarize(records)}
    for k,d in results.items():
        for a,groups in d.items():
            identical=load(data/'paired-answers.json')[k][a].get('work_identical',{})
            for arm,tag in [('17','candidate'),(a,'other')]:
                assert groups['identical'][arm]['total']==identical.get(tag,0)
                assert groups['identical'][arm]['cases']==identical.get('cases',0)
    save(data/'reuse.json',results)
    history={'current':answer_history(inputs[-25:]),'stage':answer_history(inputs)}
    save(data/'answer-history.json',history)
    bands={k:{a:{name:interval(subset,a,width)for name,width in [('case',1),('group',5)]}
            for a in ['11','N','G17']}for k,subset in [('current',records[-25:]),('stage',records)]}
    save(data/'work-intervals.json',bands)
    print('Work by finding version reconciled')
if __name__=='__main__':run(Path(sys.argv[1]))
