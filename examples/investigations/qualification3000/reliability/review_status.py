"""Post-lock source challenge. Primary scores and their embedded holds never change."""
from session import *
from collections import Counter
def check(root):
    review=root/'TimeReview'
    packet=load(root/'packets.json')[0]
    expected='\n'.join([packet['claims'][1]['text']]+[k+' '+v['text'] for k,v in packet['sources'].items()])+'\n'
    assert (review/'record.txt').read_text()==expected
    answer,note=(review/'result.txt').read_text().strip().split('|')
    assert answer=='x' and note
    primary=load(HERE/'data/001-100.json')
    cases={};holds=set();opened=set();stage={a:Counter() for a in ARMS}
    for name,pin0 in zip(['archive','disclosure','custody','reliability'],primary['previous']+[primary['current']],strict=True):
        part=root.parent/('core-'+name)
        d=load(part/'scored.json')
        assert pin(d)==pin0
        cases.update({int(n):v for n,v in d['cases'].items()})
        holds.update(d['checks']['holds'])
        for n,row in zip(sorted(map(int,d['cases'])),load(part/'packets.json'),strict=True):
            for a,grades in d['checks']['grades'][str(n)].items():
                for j,q in enumerate(row['claims']):
                    ref=q['key'][0]['answer']
                    target='unknown' if ref=='u' else 'determinate'
                    marked=grades[0][2][j]
                    c=stage[a]
                    c[target]+=1
                    c[target+'_supported']+=int(marked==ref.upper())
                    c[target+'_omissions']+=int(marked=='-')
                    if marked!=ref.upper():
                        c['early_miss' if q['opening']=='a' else 'later_or_disputed_miss']+=1
            opened.add(pin([row['day'],row['alert']]))
    assert len(cases)==len(opened)==100 and len(holds)==primary['counts']['hold']
    overall=holds|{326}
    official={};strata={}
    for a in ARMS:
        c=Counter()
        for n,record in cases.items():
            v=record[a]['counts']
            if n in overall:continue
            for field in ('cases','complete_supported','complete_reconstruction','due','correct','supported','reviewed_findings','reconstructed','safe','all_checks'):
                c[field]+=v[field]
            if v.get('opening_due',0):c['evaluable_content_passes']+=v['all_checks']
        official[a]=c
        strata[a]={}
        for name,starts in [('status',[251]),('disclosures',[276,301]),('retrospectives',[326])]:
            ids=[n for start in starts for n in range(start,start+25)]
            c=Counter()
            for n in ids:c.update(cases[n][a]['counts'])
            strata[a][name]=c
    out=dict(originals=stage,record=pin([expected,answer,note]),confirmed_ambiguous=76,locked_holds=sorted(n-250 for n in holds),
        all_holds=sorted(n-250 for n in overall),reviewed=100,without_hold=100-len(overall),diagnostic_without_holds=official,
        by_source_including_holds=strata,unmeasurable_early=[n-250 for n,r in cases.items() if not r['15']['counts'].get('opening_due',0)])
    save(HERE/'data/review-status.json',out)
    print('holds',out['all_holds'],'zero early',out['unmeasurable_early'])
if __name__=='__main__':check(Path(sys.argv[1]))
