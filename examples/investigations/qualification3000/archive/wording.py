from sensitivity import *
from evaluate import panel,sample
def compare(root,rows,b,grades,cases):
    project(root,rows,b)
    labels=load(root/f'aliases{b}.json')
    marks=(root/f'Assess{b}/marks.txt').read_text().splitlines()
    out=defaultdict(Counter)
    for line,alias in zip(marks,sorted(labels),strict=True):
        k,s,note=map(str.strip,line.split('|'));n,a,stage,questions=labels[alias]
        assert k==alias and set(s)<=set('01') and note
        for j,now in zip(questions,s,strict=True):
            then=grades[n][a][0][stage][j]
            kind='first' if stage==0 else 'second'
            out[a][kind+'_'+then+now]+=1
            cases[n][a]['counts']['diagnostic_'+kind]+=int(now)
            if stage and now=='1' and grades[n][a][0][2][j]==rows[n]['claims'][j]['key'][0]['answer'].upper():
                out[a]['asked_and_supported']+=1
    return out
def summarize(root):
    rows=setup(root)
    cases,private=panel(root,rows,BLOCKS)
    sums=defaultdict(Counter);marks={}
    for b in BLOCKS:
        batch=compare(root,rows,b,private['grades'],cases)
        marks[b]=f.digest((root/f'Assess{b}/marks.txt').read_bytes())
        for a,g in batch.items():sums[a].update(g)
    for a,v in sums.items():
        for s in ('first','second'):
            assert sum(v[s+'_'+x] for x in ('00','01','10','11'))==37
            v[s+'_old']=v[s+'_10']+v[s+'_11']
            v[s+'_new']=v[s+'_01']+v[s+'_11']
            assert v[s+'_old']==sum(z[a]['counts']['second' if s=='second' else 'opening'] for z in cases.values())
        v['complete']=sum(z[a]['counts']['diagnostic_second']==z[a]['counts']['opening_due'] for z in cases.values())
    contrasts={a+'-'+b:sample(cases,a,b,'diagnostic_second','opening_due') for a,b in [('15','11'),('15','N'),('11','N')]}
    save(HERE/'data/wording.json',dict(arms=sums,contrasts=contrasts,marks=marks,question_receipt=f.digest((root/'Mapping/questions.txt').read_bytes())))
    print({a:[v['first_new'],v['second_new'],v['second_old']] for a,v in sums.items()})
if __name__=='__main__':summarize(Path(sys.argv[1]))
