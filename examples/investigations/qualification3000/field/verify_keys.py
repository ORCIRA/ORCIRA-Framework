"""Replay both existing independent reference reviews from the sealed records."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'premises'))
from assess17 import findings,read,commit,need
from analysis16 import decisions,overlap
def verify(sealed,previous,premises):
    frozen=read(sealed/'stage-100.canonical.json')
    trace=read(previous/'trace.json')
    keys={t['event']:k for k,t in trace.items()}
    first={keys[r['event']]:frozen['packets'][r['position']] for r in frozen['register']}
    need(len(first)==100 and commit(first)==read(previous/'updated.json')['protected_assignments'],'wrong source population')
    (left,right),truth,queue,a,b=decisions(previous,first)
    referrals={tuple(t['key']):t for t in read(previous/'references.json')}
    need(len(truth)==1377 and set(queue)==set(referrals),'reference coverage')
    for pos,t in truth.items():
        if pos not in queue:
            need(t['answer']!='u' and overlap([left[pos],right[pos],t]),'unreviewed proof')
        elif referrals[pos]['reason']=='matched':
            z=tuple(referrals[pos]['selected'])
            need(z in a[pos]&b[pos] and z[0]==t['answer'] and z[1] in t['sources'],'not a reviewed original option')
    findings(premises,previous,first)
    print('Replayed both prior reviews across',len(truth),'evidence states')
if __name__=='__main__':verify(*map(Path,sys.argv[1:]))
