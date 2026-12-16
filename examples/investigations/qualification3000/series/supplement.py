"""Extend an origin screen without replacing earlier accept or hold decisions."""
from intake import *
from collections import Counter

def decisions(folder):
    records=[line.split(' / ',1)[0] for line in (folder/'current.txt').read_text().splitlines()]
    lines=(folder/'decisions.txt').read_text().splitlines()
    seen=set()
    for row in lines:
        code,choice,note=map(str.strip,row.split('|'))
        assert code in records and code not in seen and choice in ('accept','hold') and note
        seen.add(code)
    assert len(records)==len(seen)
    return lines

def combine(root,number,finish):
    original=root/'ScreenRound1'
    dest=root/'Screen'
    current=root/('ScreenRound'+str(number))
    previous=[root/('ScreenRound'+str(x))for x in range(1,number)]
    assert number>=2
    earlier=(original/'history.txt').read_text()
    prior=''.join((r/'current.txt').read_text()for r in previous)
    previous_calls=[l for r in previous for l in decisions(r)]
    parts=(loc(root)[0]/'authors.txt').read_text().strip()
    screen(root,parts)
    full=(dest/'current.txt').read_text()
    assert earlier==(dest/'history.txt').read_text() and full.startswith(prior) and len(full)>len(prior)
    save(current/'history.txt',earlier+prior)
    save(current/'current.txt',full[len(prior):])
    if finish:
        combined=previous_calls+decisions(current)
        save(dest/'decisions.txt','\n'.join(combined)+'\n')
        verified=origins(root,parts)
        print(Counter((tag[1]=='1',choice)for tag,choice in verified.items()))
    else:
        print(len((full[len(prior):]).splitlines()),'additional proposals')
if __name__=='__main__':
    os.umask(0o077)
    assert sys.argv[3] in ('start','finish')
    combine(Path(sys.argv[1]),int(sys.argv[2]),sys.argv[3]=='finish')
