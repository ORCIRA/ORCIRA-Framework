"""Mask public project observations and register simulated revisions apart from originals."""
from observed import *


def rank(value):
    return sha(value.encode())


def select(days, data):
    groups = [[],[],[],[]]
    for day in sorted(days):
        if day.year not in YEARS:
            continue
        for h in range(24):
            times = slots(day,h)
            for lang in PROJECTS:
                values = [data[lang].get(t) for t in times]
                if compare(values,20) == 'U':
                    continue
                m = sum(sorted(values[1:])[1:3])
                i = 0 if compare(values,20)=='Y' else 1 if compare(values,10)=='Y' else 2 if 2*values[0]>=m else 3
                groups[i].append((rank(f'13-check|{times[0]}|{lang}'),day,h,lang,values))
    chosen = {}
    for level, group in enumerate(groups):
        n=0
        for key,day,h,lang,values in sorted(group):
            if n==4:break
            if day not in chosen:
                chosen[day]=(level,key,h,lang,values)
                n+=1
    return chosen


def design(days, data):
    items = []
    for i,(day,(level,key,h,lang,values)) in enumerate(select(days,data).items(),1):
        peer = PROJECTS[(PROJECTS.index(lang)+1)%3]
        times = slots(day,h)
        peer_value = data[peer].get(times[0])
        require(peer_value is not None, 'peer observation unavailable')
        labels = sorted('ABCDEF', key=lambda v:rank(key+v))
        rows = [f'{labels[j]} P W{j} H0 {v}' for j,v in enumerate(values)]
        rows.append(f'{labels[5]} Q W0 H0 {peer_value}')
        j = 0 if i%2 else 1+((i//2-1)%4)
        other = data[lang].get(slots(day, (h + 1) % 24)[j])
        require(other is not None, 'wrong-hour example unavailable')
        middle = sum(sorted(values[1:])[1:3])
        replacement = values[j]
        if i%2:
            replacement = (2*middle)//5 + (1 if compare(values,20)=='Y' else -1)
            require(replacement>=0, 'negative amendment')
        body = ['S Historical recorded pageview counts only. Revisions are exercises, not historical claims.',
                'Reading 0. Columns are row, project, relative week, hour, count.',*sorted(rows),
                f'Revision 1. Withdraw {labels[j]}. Add G P W{j} H1 {other}',
                f'Revision 2. Withdraw G. Add H P W{j} H0 {replacement}']
        items.append(dict(token=rank('masked|'+key)[:12],stratum=level, project=lang, hour=times[0],
                          lines=body, origin=key, amended=bool(i%2)))
    return items


def materials(items, reader):
    order = sorted(items,key=lambda i:rank(reader+i['origin']))
    exports = ['Packet '+x['token']+'\n'+'\n'.join(x['lines']) for x in order]
    return ('\n\n'.join(exports)+'\n').encode()


def prepare(archive, dest):
    days, _, data, info = series(archive)
    items = design(days,data)
    dest.mkdir(mode=0o700)
    write_json(dest/'packets.json', items)
    for reader in ('A','B'):
        target=dest/reader
        target.mkdir(mode=0o700)
        save(target/'TASK.md',(HERE/'TASK.md').read_bytes())
        save(target/'exports.txt',materials(items, reader))
    files = {str(f.relative_to(dest)):sha(f.read_bytes()) for f in dest.rglob('*') if f.is_file()}
    write_json(dest/'sealed.json',dict(files=files,archive=info['receipts']))
    print('packets',len(items), 'per stratum', sorted(Counter(v['stratum'] for v in items).values()))


if __name__=='__main__':
    os.umask(0o077)
    prepare(*map(Path,sys.argv[1:]))
