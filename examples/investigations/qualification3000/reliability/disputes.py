"""Describe blind re-reads separately and leave all original grades intact."""
from session import *
from collections import Counter,defaultdict
def analyze(root):
    record=load(root/'scored.json')
    checks=record['checks']
    keys=load(root/'packets.json')
    deltas=defaultdict(Counter); decisions={};emissions=[]
    for b in BLOCKS:
        file=root/f'Conflict{b}.json'
        if not file.exists():continue
        addresses=load(file)
        lines=(root/f'Conflict{b}/decisions.txt').read_text().splitlines()
        assert len(lines)==len(addresses)
        for line in lines:
            tag,v,note=map(str.strip,line.split('|'))
            assert v in ['x','y','u','n'] and tag not in decisions and note
            n,stage,j,candidates=addresses[tag]
            decisions[tag]=[v,note]
            before=keys[n-326]['claims'][j]['key'][stage]['answer']
            assert before in candidates and n in checks['holds']
            emissions.append(dict(case=n-250,stage=stage,question=j+1,locked=before,independent=v))
            for a,grades in checks['grades'][str(n)].items():
                mark=grades[stage][2][j]
                if v!='x':
                    deltas[a]['matching_supported_marks']+=int(mark==v.upper())-int(mark==before.upper())
                    deltas[a]['matching_answer_marks']+=int(mark.lower()==v)-int(mark.lower()==before)
    assert len(decisions)==len(checks['counterclaims'])
    save(HERE/'data/disputes.json',dict(receipt=pin(decisions),reviews=emissions,diagnostic_changes=deltas))
    print(emissions,dict(deltas))
if __name__=='__main__':analyze(Path(sys.argv[1]))
