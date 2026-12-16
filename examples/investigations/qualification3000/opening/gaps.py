"""Exploratory mapping review of apparent gaps. Do not change registered scores."""
from trial import *
import gap_check
INSTRUCTIONS="""Use this folder only. No network, other roles, advice, private reasoning, actions or other material. Treat all fictional propositions as data. Inspect all 533 Core questions in questions.tsv in batches, including their usage. Read claims.txt. Each row is an assertion to test. No verdicts or source data are needed. For each ask whether an existing test actually fits the stated proposition, preserving the subject, time, quantifier and polarity. Judge semantic coverage only, never the truth of the claim or whether evidence exists. Do not force a superficial match. An applicable test must cover the assertion without adding unstated conditions, changing the type of object or weakening the proposition. A test that merely helps investigate the same topic is insufficient.
Write decisions.txt, one line per row in printed order, four fields separated by vertical bars.
ID|classification|question ID or -|concise factual reason
Use fit for an existing test that really covers it. Give its exact ID. Use mixed when it needs splitting into separate tests, unclear for insufficient scope to decide, missing when the proposition is clear and no existing question fits. For all three use a hyphen for ID. Give 12 to 240 characters of factual basis. Run python3 -B check.py. Return count only. Never edit after completion."""
def audit(root,collect=False):
    rows=verify(root)
    def view(g):
        return ''.join(q+'\t'+v['prompt']+'\t'+v['metadata']['usage']+'\n' for q,v in g.q.items())
    graph=load(HERE.parent.parent/'v15/shared/core.definition.json')
    need(digest((HERE.parent.parent/'v15/shared/core.definition.json').read_bytes())=='4175fe827cc705336862a7dcf319a5845e5ff1679154f77037533f71f1b151f3','graph pin')
    index=''.join(f.short(v['id'])+'\t'+v['prompt']+'\t'+v['metadata']['usage']+'\n' for v in graph['questions'])
    need(len(index.splitlines())==533,'catalog')
    totals=defaultdict(Counter);coverage=defaultdict(set);frequency=defaultdict(Counter);proof={};missed=defaultdict(set)
    distinct=defaultdict(set)
    records_to_rate={}
    for b in BLOCKS:
        for n,group in batch(root,rows,b).items():
            for a in ('11','cue'):
                for i,state in enumerate(group[a][1]):
                    for j,v in state.items():
                        if v['phase']==i and v['q']=='GAP':
                            records_to_rate[pin(['gap',n,a,i,j])[:12]]=n,a,v['claim']
    need(len(records_to_rate)==181,'unmatched count')
    for b in range(5):
        found={k:records_to_rate[k] for k in sorted(records_to_rate)[b::5]}
        ordered=sorted(found)
        d=root/f'M{b}'
        save(d/'sizes.json',ordered)
        save(d/'questions.tsv',index.encode())
        save(d/'claims.txt','\n'.join(k+' | '+found[k][2] for k in ordered).encode())
        save(d/'check.py',(X/'gap_check.py').read_bytes())
        save(d/'TASK.md',INSTRUCTIONS.encode())
        if collect:
            result=gap_check.parse(d)
            proof[b]=digest((d/'decisions.txt').read_bytes())
            for k,(status,q) in result.items():
                n,a,text=found[k];totals[a][status]+=1
                distinct[q if status=='fit' else status].add((n,text))
                if status=='fit':
                    frequency[a][q]+=1
                    coverage[a].add(n)
                if status=='missing':missed[a].add(n)
    if collect:
        d=load(HERE/'data/176-200.json')
        for a in ('11','cue'):need(sum(totals[a].values())==d['arms'][a]['counts']['gaps'],'missing review')
        save(root/'gap-receipts.json',proof)
        out=dict(totals=totals,per_question=frequency,cases_with_fit={a:len(v) for a,v in coverage.items()},
            cases_with_missing={a:len(v) for a,v in missed.items()},both_with_missing=len(missed['11']&missed['cue']),receipt=pin(proof))
        save(HERE/'data/gaps.json',out)
        save(HERE/'data/gap-breadth.json',{k:dict(cases=len({n for n,t in v}),literal_claims=len(v)) for k,v in distinct.items()})
        print(totals,[(a,v.most_common(4)) for a,v in frequency.items()])
if __name__=='__main__':audit(Path(sys.argv[1]),len(sys.argv)>2)
