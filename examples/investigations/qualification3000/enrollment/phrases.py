"""Sensitivity analysis after the initial screen. Preserve the registered flags."""
from pathlib import Path
import sys
from collections import Counter,defaultdict
from lineage import frame,features,read,need
from intake import store,commit

def audit(sealed):
    rows,_,pairs=frame(sealed)
    need(read(sealed/'pairs.json')==pairs,'pair list changed')
    grams={k:features(r)['grams'] for k,r in rows.items()}
    matches=[]
    table=defaultdict(Counter)
    for pair in pairs:
        x,y=pair['left'],pair['right']
        common=grams[x]&grams[y]
        plain=sum('#' not in phrase for phrase in common)
        n=table['previous' if pair['prior'] else 'within']
        n['pairs']+=1
        n['cue']+=pair['cue']
        n['phrases']+=bool(common)
        n['numeric_in_all_shared_phrases']+=bool(common) and not plain
        n['at_least_one_plain_phrase']+=bool(plain)
        n['at_least_two_plain_phrases']+=plain>=2
        n['only_numeric_tokens']+=common=={('#','#','#','#')}
        if plain:
            matches.append((-plain,x,y))
    text=''.join(f'{x} {y} {-n}\n' for n,x,y in sorted(matches))
    return dict(statistics=dict(table),cue_commitment=commit(text)),text

if __name__=='__main__':
    archive,work=map(Path,sys.argv[1:])
    result,cues=audit(archive)
    store(archive/'phrase-sensitivity.json',result)
    for code in ['I1','I2']:
        with (work/code/'phrase-pairs.txt').open('x') as f:
            f.write(cues)
    print(result)
