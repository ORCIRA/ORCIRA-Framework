"""Wording diagnostic only. Preserve the locked grade."""
from run import *
from collections import defaultdict,Counter
def project(root,rows,b):
    ids=load(root/'question-aliases.json')
    qs=defaultdict(dict)
    for line,k in zip((root/'Mapping/questions.txt').read_text().splitlines(),sorted(ids),strict=True):
        name,text=map(str.strip,line.split('|'))
        assert name==k and text
        n,j=ids[k];qs[n][j]=text
    _,runs=check_review(root,rows,b)
    prompts={};labels={}
    for n,arms in runs.items():
        tests=sorted(qs[n])
        for a in ('N','11','15'):
            for t in (0,1):
                token=pin(['blind',n,a,t])[:9]
                labels[token]=[n,a,t,tests]
                prompts[token]='\n'.join(['Run '+token+' / Alert: '+rows[n]['alert']]+[
                    f'{k}. {qs[n][j]}' for k,j in enumerate(tests,1)]+['Plan / '+' / '.join(arms[a][0][t])])
    assert len(labels)==30
    save(root/f'aliases{b}.json',labels)
    save(root/f'Assess{b}/plans.txt',('\n\n'.join(prompts[k] for k in sorted(prompts))+'\n').encode())
    save(root/f'Assess{b}/TASK.md',b"""Independently compare each anonymous plan with its numbered questions in plans.txt. The questions were reworded without hidden answers. Judge the investigative question pursued, never require a prediction of unknown values. Require the actual subject and relation at issue. Generic impact does not cover a specific test of affected population. Accept equivalent focused wording. A question about whether the operator confirmed a cause is distinct from a test of actual causation. Mark 1 only for direct pursuit, 0 otherwise. No hindsight or guesses. Write marks.txt in printed order, ID|one digit per numbered question together|brief observable reason for any misses or hyphen for all covered. No extra pipes, blank lines or headings. No outside files, network, real actions or advice. Return counts only.""")
if __name__=='__main__':
    root=Path(sys.argv[1]);rows=setup(root)
    for b in map(int,sys.argv[2:]):project(root,rows,b)
