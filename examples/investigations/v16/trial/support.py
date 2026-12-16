"""Post-trial diagnostic only. An alert can raise a question but cannot prove it."""
from collections import Counter

def check_support(state, live):
    """Read the workshop's ordered findings, including any carried-over findings."""
    flags={}
    anchored=set()
    for i,r in sorted(state.items()):
        # Uses are necessary proof inputs. A navigation parent is never proof.
        if any(j not in state or j>=i or j in flags for j in r['uses']):
            flags[i]='dependency'
        elif set(r['refs'])-set(live):
            flags[i]='retired'
        elif r['refs'] or anchored.intersection(r['uses']):
            anchored.add(i)
        elif r['a'] in ('y','n'):
            flags[i]='no_citation'
    return flags

def measure(root):
    from workshop import load,pin,save,review,setup,HERE,BLOCKS,f,ARMS
    data=load(root/'scored.json')
    assert pin(data)==load(HERE/'data/scores.json')['receipt']
    rows,stamp=setup(root)
    assert stamp==(HERE/'replay.sha256').read_text().strip()
    out={a:Counter() for a in ARMS}
    for b in BLOCKS:
        _,records=review.project(root,rows,b)
        for n,arms in records.items():
            for a,(_,states) in arms.items():
                c=out[a]
                distinct=set()
                for i,state in enumerate(states):
                    judged=set(data['review']['grades'][str(n)][a][i][3])
                    flags=check_support(state,f.active(rows[n],i))
                    firm={j for j in flags if state[j]['a']!='u'}
                    distinct.update(firm)
                    c.update(flags.values())
                    c.update(confirmed=len(firm & judged),other=len(firm-judged),missed=len(judged-firm),
                             tentative=len(flags)-len(firm),definite=sum(r['a']!='u' for r in state.values()))
                c.update(distinct_flagged=len(distinct),cases_flagged=int(bool(distinct)))
    save(HERE/'data/support-check.json',out)
    print('Diagnostic only',dict(out['16']))

if __name__=='__main__':
    import sys
    from pathlib import Path
    measure(Path(sys.argv[1]))
