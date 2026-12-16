"""Mask test subjects before seeing investigator results. Match original evidence only."""
from session import *
from collections import Counter,defaultdict
def export(root):
    ids={};questions={}
    for n,p in enumerate(load(root/'packets.json'),301):
        for j,question in enumerate(p['claims']):
            ident=pin(['test',n,j])[:9]
            ids[ident]=[str(n),j]
            questions[ident]=question['text']
    save(root/'subjects.json',ids)
    save(root/'Subjects/tests.txt',('\n'.join(k+' | '+questions[k] for k in sorted(questions))+'\n').encode())
def read_topics(root):
    ids=load(root/'subjects.json')
    lines=(root/'Subjects/labels.txt').read_text().splitlines()
    labels=defaultdict(dict)
    for tag,line in zip(sorted(ids),lines,strict=True):
        k,name=map(str.strip,line.split('|'))
        assert k==tag and name in ('custody','possible','view','use','count','other')
        n,j=ids[tag]
        labels[n][j]=name
    return labels
def summarize(root):
    topics=read_topics(root)
    rows=load(root/'packets.json')
    scores=load(root/'scored.json')['checks']['grades']
    data=defaultdict(lambda:defaultdict(Counter))
    for n,by_arm in scores.items():
        for a,grades in by_arm.items():
            met=set()
            for j,letter in enumerate(grades[0][2]):
                q=rows[int(n)-301]['claims'][j];ref=q['key'][0]['answer']
                key=topics[n][j];ok=letter==ref.upper()
                data[a][key].update(due=1,supported=int(ok),omitted=int(letter=='-'),unknown=int(ref=='u'),
                    unresolved_miss=int(not ok and ref=='u'))
                if ok:met.add(key)
            if met & {'custody','possible'} and 'view' in topics[n].values():
                data[a]['paired_cases'].update(due=1,view_supported=int('view' in met))
    save(HERE/'data/subjects.json',dict(arms=data,receipt=pin(topics)))
    print(data['15'])
if __name__=='__main__':
    base=Path(sys.argv[1])
    export(base)
    if len(sys.argv)>2:summarize(base)
