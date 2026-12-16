"""Secondary timing breakdown. No grading or credit changes."""
from series import *

def panel(root):
    rows,_=prepare(root,load(root/'packets.json'))
    spec=f.allocation(rows)
    raw=load(root/'scored.json')
    visible={}
    for lane,info in spec.items():
        desk,*_=snapshot(root,rows,spec,lane)
        for code,n in info['codes'].items():
            first,second=(set(z[code]) - {'-'} for z in desk.picks)
            assert len(first)==2 and len(second)<=1 and not first & second
            visible[n,info['arm']]=first|second
    assert len(visible)==125
    for b in BLOCKS:
        mapping,_=review.project(root,rows,b)
        extras=review.grade_check.parse(root/f'R{b}',extra=True)
        for tag,(n,a,i) in mapping.items():
            if i:continue
            initial,plan,marks=raw['review']['grades'][str(n)][a][0][:3]
            for j,q in enumerate(rows[n]['claims']):
                # Separate the strict consensus from the two directions of disagreement.
                when='early' if q['opening']=='a' else 'later' if q['author']==q['reader']=='e' else 'timing_split'
                assert (when=='early')==(q['author']==q['reader']=='a')
                kind='prior' if '1' in (initial[j],plan[j]) else 'new' if extras[tag][j]=='1' else 'unlisted'
                key=q['key'][0]['answer']
                tally=Counter(due=1,unknown=int(key=='u'),supported=int(marks[j]==key.upper()),
                       unknown_supported=int(marks[j]=='U' and key=='u'),omitted=int(marks[j]=='-'))
                yield a,when,kind,q['trigger'] in visible[n,a],tally

def summarize(records):
    result={a:defaultdict(Counter) for a in ARMS}
    for a,when,kind,visible,tally in records:
        out=result[a]
        for label in ['all',when,kind,when+'_'+kind]:
            out[label].update(tally)
        if when=='later' and kind!='prior':
            key='shown' if visible else 'remaining'
            for label in [key,key+'_'+kind]:out[label].update(tally)
    return result

def verify(result,panels,questions):
    def same(x,y):
        for k in ('due','supported','omitted'):
            assert x.get(k,0)==y.get(k,0),(k,x,y)
    for a,r in result.items():
        c=panels['arms'][a]
        q=questions[a]
        same(r['all'],q['initial'])
        same(r['early'],q.get('early',{}))
        same(r.get('later',Counter())+r.get('timing_split',Counter()),q.get('later',{}))
        for key,reference in [('prior',['open','plan']),('new',['records']),('unlisted',['never'])]:
            same(r.get(key,{}),sum((Counter(q.get(x,{})) for x in reference),Counter()))
        assert r['all']['unknown']==c['counts']['unresolved']
        assert r['all']['unknown_supported']==c['counts'].get('unresolved_supported',0)
        assert r['later']['due']==c['pre']['agreed_later_due']
        assert r.get('shown',Counter())+r.get('remaining',Counter())+r.get('later_prior',Counter())==+r['later']

def run(root):
    end=stage(root);dest,_=loc(root);records=[]
    for n in range(125,end+1,25):
        current=list(panel(root.parent/('core-evidence' if n==125 else 'core-'+str(n))))
        records.extend(current)
    output={}
    for k,data,metric in [('current',current,'scores'),('stage',records,'pooled')]:
        output[k]=summarize(data)
        verify(output[k],load(dest/'data'/(metric+'.json')),load(dest/'data/questions.json')[k])
    save(dest/'data/surfaced.json',output)
    print('Initial question timing and requested records verified')

if __name__=='__main__':run(Path(sys.argv[1]))
