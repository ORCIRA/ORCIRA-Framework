from pathlib import Path
from collections import Counter
import re
def check(path,ids):
    decisions={}
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        k,status,family,rel,basis=[v.strip() for v in line.split('|')]
        links=set(rel.split(',')) if rel!='-' else set()
        if k not in ids or k in decisions or status not in ['pass','hold','reject'] or family not in list('MFXPTLODU'):
            raise ValueError('bad rating '+k)
        if not links<=ids or k in links or len(basis)<12:
            raise ValueError('check linkage '+k)
        if status=='pass' and (links or family in ('D','U')):
            raise ValueError('cannot pass '+k)
        decisions[k]=dict(status=status,group=family,links=sorted(links),basis=basis)
    if set(decisions)!=ids:
        raise ValueError('missing decisions '+str(sorted(ids-set(decisions))))
    return decisions
if __name__=='__main__':
    ids=set(re.findall('^## (W[0-9]{3})$',Path('cards.txt').read_text(),re.M))
    if len(ids)!=119:
        raise ValueError('card set changed')
    print(Counter(v['status'] for v in check(Path('decisions.txt'),ids).values()))
