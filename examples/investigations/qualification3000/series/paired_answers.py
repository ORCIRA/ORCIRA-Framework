"""Same event, proposition and revision in each condition. No new credit or cases."""
from series import *

def outcome(left,right):
    return ('neither','other','candidate','both')[2*int(left)+int(right)]

def collect(root):
    records=[]
    for end in range(125,stage(root)+1,25):
        path=root.parent/('core-evidence' if end==125 else 'core-'+str(end))
        folder=M if end==125 else BASE/str(end)
        raw=load(path/'scored.json')
        assert pin(raw)==load(folder/'data/scores.json')['receipt']
        packets=load(path/'packets.json')
        assert pin(packets)==load(path/'frozen.json')['packets']
        for i,p in enumerate(packets):
            grades=raw['review']['grades'][str(376+i)]
            counts={a:Counter(row['counts'])for a,row in raw['cases'][str(376+i)].items()}
            records.append((p['claims'],grades,counts))
    return records

def paired(records,other):
    rows=defaultdict(Counter)
    for claims,grades,counts in records:
        left,right=grades['17'],grades[other]
        difference=0
        different=False
        for j,q in enumerate(claims):
            initially=outcome(left[0][0][j]=='1',right[0][0][j]=='1')
            planned=outcome(left[0][1][j]=='1',right[0][1][j]=='1')
            if q['opening']=='a':
                rows['alert'][initially]+=1
                rows['plan'][planned]+=1
                rows['plan_given_alert_'+initially][planned]+=1
            for r,k in enumerate(q['key']):
                expected=k['answer'].upper()
                a=left[r][2][j]==expected
                b=right[r][2][j]==expected
                difference+=int(a)-int(b)
                different |= a!=b
                result=outcome(a,b)
                phase='updates' if r else 'initial'
                kind='unknown' if expected=='U' else 'determinate'
                for label in ['support',phase,kind,phase+'_'+kind]:
                    rows[label][result]+=1
                if not r:
                    rows['support_given_plan_'+planned][result]+=1
        side='candidate' if difference>0 else 'other' if difference<0 else 'tied'
        rows['events'][side]+=1
        label=side if difference else 'tradeoffs' if different else 'identical'
        rows['work_'+label].update(cases=1,candidate=counts['17']['work_total'],other=counts[other]['work_total'])
        for arm,tag in [('17','candidate'),(other,'other')]:
            rows['audit_'+tag+'_'+label].update({field:counts[arm][field] for field in
               ('complete_supported','complete_reconstruction','safe','unsupported','stale',
                'scope_shifts','reviewed_findings','reconstructed','dependencies','reassessed')})
        if not different:
            for key in ('complete_reconstruction','safe'):
                rows['identical_'+key][outcome(counts['17'][key],counts[other][key])]+=1
    return rows

def verify(rows,reference,other):
    a,b=[Counter(reference['arms'][x]['counts']) for x in ('17',other)]
    for key,field,den in [('alert','opening','opening_due'),('plan','second','opening_due'),
                        ('support','supported','due'),('unknown','supported_u','due_u'),
                        ('initial_unknown','unresolved_supported','unresolved'),
                        ('initial_determinate','determinate_supported','determinate')]:
        r=rows[key]
        assert r['both']+r['candidate']==a[field]
        assert r['both']+r['other']==b[field]
        assert sum(r.values())==a[den]==b[den]
    work=sum((v for k,v in rows.items() if k.startswith('work_')),Counter())
    assert sum(rows['events'].values())==reference['cases']==work['cases']
    assert work['candidate']==a['work_total'] and work['other']==b['work_total']
    for tag,expected in [('candidate',a),('other',b)]:
        aggregate=sum((v for k,v in rows.items()if k.startswith('audit_'+tag+'_')),Counter())
        assert all(expected[k]==n for k,n in aggregate.items())
    assert rows['support']==rows['initial']+rows['updates']==rows['unknown']+rows['determinate']

def run(root):
    dest,_=loc(root)
    records=collect(root)
    output={}
    for key,data,source in [('current',records[-25:],'scores'),('stage',records,'pooled')]:
        reference=load(dest/f'data/{source}.json')
        output[key]={}
        for other in ('N','11','G17'):
            rows=paired(data,other)
            verify(rows,reference,other)
            output[key][other]=rows
    save(dest/'data/paired-answers.json',output)
    print('Matched support, discovery and individual events reconciled')

if __name__=='__main__':run(Path(sys.argv[1]))
