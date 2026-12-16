"""Blind, compact investigation maps. Separate replayability, meaning and exact key citations."""
from pathlib import Path
from collections import Counter
import csv,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
from v9.compact import Replay
def read(p):return json.loads(p.read_bytes())
def study(out):
    out.mkdir(exist_ok=True,parents=True)
    rows=[];metrics={}
    for group,revision in [('before','v9'),('after','v10')]:
        base=HERE/group
        graph=Replay(HERE.parents[2]/revision/'shared/core.definition.json')
        grades=read(base/'judgment.json')
        totals=Counter()
        for packet,keys in zip(read(HERE/'packets.json'),read(HERE/'key.json'),strict=True):
            k=packet['id']
            trial=read(base/(k+'.json'))
            assert trial['id']==k
            visits=trial['steps']
            counts,issues=graph.replay(group,visits)
            assert not issues,(group,k,issues)
            totals.update(visits=len(visits),starts=sum(not s['from']for s in visits),
                          transitions=sum(bool(s['from'])for s in visits),otherDependencies=sum(len(s['deps'])for s in visits))
            refs=[set()]
            valid={f'E{i}' for i in range(1,len(packet['exhibits'])+1)}
            for j,s in enumerate(visits,1):
                assert s['claim'].strip() and s['why'].strip() and set(s['refs']) and set(s['refs'])<=valid
                if s['a']=='unknown':assert s['gap'].strip() and s['reopen'].strip()
                refs.append(set(s['refs']).union(*(refs[i]for i in [s['from'],*s['deps']])))
            for j,(text,key,ans,review) in enumerate(zip(packet['tests'],keys,trial['answers'],grades[k],strict=True),1):
                grade,note=review
                via=ans['via']
                assert set(ans['refs']) and set(ans['refs'])<=valid and all(0<v<len(refs)for v in via)
                assert grade in ('direct','partial','absent','wrong')and note.strip()
                carried=bool(via) and set(ans['refs'])<=set().union(*(refs[v] for v in via))
                correct=key[0]==ans['a']
                cites=set(key[1:])<=set(ans['refs'])
                supported=correct and carried and grade=='direct'
                totals.update(answers=1,correct=correct,supported=supported,allKeyExhibits=cites,
                              supportedWithAllKeyExhibits=supported and cites)
                rows.append(dict(group=group,case=k,item=j,claim=text,expected=key[0],given=ans['a'],correct=correct,
                    via=' '.join(map(str,via)),cited=' '.join(ans['refs']),allKeyExhibits=cites,citationsReachable=carried,
                    grade=grade,supported=supported,basis=note))
        assert totals['answers']==25
        metrics[group]=dict(pin=graph.pin,**totals)
    (out/'maps.json').write_text(json.dumps(metrics,indent=2)+'\n')
    print(metrics)
    with (out/'claims.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
if __name__=='__main__':study(Path(sys.argv[1]))
