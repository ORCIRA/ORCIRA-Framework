"""Track initial issues through both plans and the original report. No rescoring."""
from paired_answers import collect
from series import ARMS, Counter, Path, loc, save, sys

def summarize(records):
    report={}
    for arm in ARMS:
        rows={k:{p:Counter() for p in ('00','01','10','11')}
              for k in ('all','early','later','timing_split')}
        for claims,grades,_ in records:
            first,second,verdict=grades[arm][0][:3]
            assert len(claims)==len(first)==len(second)==len(verdict)
            for j,q in enumerate(claims):
                timing=('early' if q['opening']=='a' else 'later'
                        if q['author']==q['reader']=='e' else 'timing_split')
                path=first[j]+second[j]
                key=q['key'][0]['answer']
                mark=verdict[j]
                assert mark in ('-','Y','N','U','y','n','u')
                result=('omitted' if mark=='-' else 'incorrect' if mark.lower()!=key
                        else 'supported' if mark.isupper() else 'weak')
                for k in ('all',timing):
                    cell=rows[k][path]
                    cell['due']+=1
                    cell[result]+=1
                    if key=='u':
                        cell['unknown']+=1
                        cell['unknown_'+result]+=1
        report[arm]=rows
    return report

if __name__=='__main__':
    root=Path(sys.argv[1])
    records=collect(root)
    save(loc(root)[0]/'data/question-path.json',
         {'current':summarize(records[-25:]),'stage':summarize(records)})
    print('Both plans traced to original answers')
