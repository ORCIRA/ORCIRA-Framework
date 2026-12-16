"""Post-trial diagnostics. Keep the locked primary outcome unchanged."""
from series import *
import evidence_audit, work_detail
def recount(path):
    raw=load(path/'scored.json')
    root=path
    rows=dict(enumerate(load(root/'packets.json'),376))
    cases=raw['cases']
    phases={a:defaultdict(Counter) for a in ARMS}
    for b in BLOCKS:
        mapping,_=review.project(root,rows,b)
        extras=review.grade_check.parse(root/f'R{b}',extra=True)
        after={mapping[k]:v for k,v in extras.items()}
        for n in range(b*5-4,b*5+1):
            for a in ARMS:
                marks=raw['review']['grades'][str(n)][a]
                original,plan=marks[0][:2];new=after[n,a,0]
                for j,q in enumerate(rows[n]['claims']):
                    category='open' if original[j]=='1' else 'plan' if plan[j]=='1' else 'records' if new[j]=='1' else 'never'
                    known=q['key'][0]['answer']!='u'
                    timing=q['opening']=='a'
                    for i,k in enumerate(q['key']):
                        mark=marks[i][2][j]
                        part='updates' if i else 'initial'
                        labels=[part,part+('_unknown' if k['answer']=='u' else '_determinate')]
                        if not i:
                            labels.extend([category,category+('_known'if known else '_unknown'),
                                'early'if timing else 'later','second_plan'if plan[j]=='1'else 'absent_plan'])
                        for label in labels:
                            phases[a][label].update(due=1,explicit=int(mark!='-'),supported=int(mark==k['answer'].upper()),
                                correct=int(mark.lower()==k['answer']),omitted=int(mark=='-'))
                        if i and mark=='-' and marks[i-1][2][j]=='-':
                            phases[a][part]['continued_omissions']+=1
    return phases

def run(root):
    end=stage(root)
    dest,_=loc(root)
    for mod in (evidence_audit,work_detail):mod.HERE=dest
    evidence_audit.register=register
    evidence_audit.audit(root)
    work_detail.totals(root)
    pooled={a:defaultdict(Counter) for a in ARMS}
    for last in range(125,end+1,25):
        base=root.parent/('core-evidence'if last==125 else 'core-'+str(last))
        by=recount(base)
        for a in ARMS:
            for k,v in by[a].items():pooled[a][k].update(v)
    for source,target in [(by,'scores'),(pooled,'pooled')]:
        arms=load(dest/('data/'+target+'.json'))['arms']
        for a,v in source.items():
            assert sum(v[k]['due'] for k in ['open','plan','records','never'])==v['initial']['due']
            for key in ('due','correct','supported'):
                assert v['initial'][key]+v['updates'][key]==arms[a]['counts'][key]
            assert v['initial']['omitted']+v['updates']['omitted']==arms[a]['counts']['missing']
    save(dest/'data/questions.json',dict(current=by,stage=pooled))
    print('question and review counts match both panels')
if __name__=='__main__':run(Path(sys.argv[1]))
