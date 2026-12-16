"""Offline calculation. All date comparisons are on the UTC calendar."""
from archive import INDEX, PROJECTS, dt, feeds, json, require, save, sha, walk, Path
from collections import Counter
from datetime import date, timedelta
from random import Random
import re
from urllib.parse import unquote
import os
import sys

HERE = Path(__file__).resolve().parent
FIRST = date(2017, 1, 1)
LIMIT = date(2026, 1, 1)
YEARS = tuple(y for y in range(2017, 2026) if y != 2022)
RULES = ((20, 2), (20, 1), (20, 3), (10, 2), (30, 2))


def dates(start, end):
    for i in range((end - start).days):
        yield start + timedelta(days=i)


def write_json(path, value):
    save(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode())


def index(paths):
    result = Counter()
    for path in paths:
        hit = re.match(r'^/wiki/Incidents/(\d{4}-\d{2}-\d{2}|\d{8})', unquote(path))
        if hit:
            try:
                d = date.fromisoformat(hit[1])
            except ValueError:
                continue
            if FIRST <= d < LIMIT:
                result[d] += 1
    return result


def controls(days):
    chosen = {}
    used = set()
    quarantine = {d + timedelta(days=x) for d in days for x in (-1, 0, 1)}
    for d in sorted(days):
        if d.year not in YEARS:
            continue
        for delta in (-1, 1, -2, 2, -3, 3, -4, 4):
            t = d + timedelta(weeks=delta)
            if t.year == d.year and t not in quarantine and t not in used:
                chosen[d] = t
                used.add(t)
                break
    return chosen


def slots(day, hour):
    return [int((day - timedelta(weeks=n)).strftime('%Y%m%d')) * 100 + hour for n in range(5)]


def unpack(rows, lang, year):
    valid = {int(d.strftime('%Y%m%d')) * 100 + h for d in dates(date(year,1,1), date(year+1,1,1)) for h in range(24)}
    data = {}
    counts = Counter(rows=len(rows), expected=len(valid))
    for row in rows:
        t = row.get('timestamp')
        if not isinstance(t, str) or not re.fullmatch('[0-9]{10}', t) or int(t) not in valid:
            counts['outside'] += 1
            continue
        slot = int(t)
        if slot in data:
            counts['duplicates'] += 1
            data[slot] = None
            continue
        expected = dict(project=lang+'.wikipedia', access='all-access', agent='user', granularity='hourly')
        v = row.get('views')
        if any(row.get(k) != x for k,x in expected.items()) or type(v) != int or not 0 <= v <= 2**53//200:
            counts['invalid'] += 1
            data[slot] = None
        else:
            data[slot] = v
    counts['missing'] = len(valid - data.keys())
    counts['usable'] = sum(v is not None for v in data.values())
    return data, counts


def series(folder):
    pins = {}
    def read(name, url):
        data = (folder / name).read_bytes()
        meta = json.loads((folder / (name+'.receipt')).read_bytes())
        require(meta['url'] == url and sha(data) == meta['sha256'], 'received edition changed')
        pins[name] = dict(sha256=sha(data), retrieved=meta['retrieved'], bytes=len(data))
        return data
    paths, total = walk(read)
    days = index(paths)
    paired = controls(days)
    data = {lang:{} for lang in PROJECTS}
    coverage = {}
    for name, url in feeds():
        lang,year = name[:2],int(name[3:7])
        row, counts = unpack(json.loads(read(name,url))['items'],lang,year)
        data[lang].update(row)
        coverage[name] = dict(counts)
    return days, paired, data, dict(unique_paths=len(paths), page_entries=total, dated_paths=sum(days.values()),
                                  receipts=pins, coverage=coverage)


def compare(counts, percent):
    if len(counts) != 5 or any(type(v) != int or v < 0 for v in counts):
        return 'U'
    a,b = sorted(counts[1:])[1:3]
    if a+b == 0:
        return 'U'
    return 'Y' if (100-percent)*(a+b) > 200*counts[0] else 'N'


def quorum(outcomes, k):
    pos = outcomes.count('Y')
    return 'Y' if pos >= k else 'N' if pos + outcomes.count('U') < k else 'U'


def evaluate(days, paired, readings):
    raw = {lang:[] for lang in PROJECTS}
    signals = {f'{p}-{k}':[] for p,k in RULES}
    for day in dates(FIRST, LIMIT):
        marks = {k:[] for k in signals}
        for h in range(24):
            keys = slots(day,h)
            values = {lang:[s.get(key) for key in keys] for lang,s in readings.items()}
            results = {p:[compare(values[lang],p) for lang in PROJECTS] for p in (10,20,30)}
            for lang, value in zip(PROJECTS,results[20]):
                raw[lang].append(value)
            for p,k in RULES:
                marks[f'{p}-{k}'].append(quorum(results[p],k))
        for tag, hours in marks.items():
            signals[tag].append(quorum(hours,1))
    return dict(days=[str(d) for d in sorted(days)], pairs={str(d):str(t) for d,t in paired.items()},
                hourly={k:''.join(v) for k,v in raw.items()}, signals={k:''.join(v) for k,v in signals.items()})


def diff(c):
    n = sum(c[k] for k in ('YY','YN','NY','NN'))
    return (c['YN']-c['NY'])/n if n else None


def contrast(byyear):
    blocks = [Counter(byyear[str(y)]) for y in YEARS]
    c = sum(blocks,Counter())
    n = sum(c.values())
    complete = sum(c[k] for k in ('YY','YN','NY','NN'))
    num = c['YN']-c['NY']
    lo = num-c['UY']-c['NU']-c['UU']
    hi = num+c['UN']+c['YU']+c['UU']
    random = Random(130025)
    draws = []
    for _ in range(10000):
        sampled = sum((blocks[random.randrange(len(blocks))] for _ in blocks),Counter())
        x = diff(sampled)
        if x is not None:
            draws.append(x)
    draws.sort()
    m = len(draws)
    return dict(pairs=n, complete=complete, cells=dict(c), listed_positive=c['YY']+c['YN'],
                control_positive=c['YY']+c['NY'], difference=diff(c),
                bounds=[lo/n,hi/n] if n else None, by_year=byyear,
                leave_out={str(y):diff(c-b) for y,b in zip(YEARS,blocks)},
                grouped=[draws[(m+39)//40-1],draws[(39*m+39)//40-1]] if m else None,
                undefined=10000-m)


def report(days, paired, result, info):
    scores = {}
    for rule, signal in result['signals'].items():
        daily = dict(zip(dates(FIRST,LIMIT),signal,strict=True))
        def tally(values):
            return dict(Counter(daily[k] for k in values))
        def compare_pairs(isolated):
            blocks = {str(y):Counter() for y in YEARS}
            for day,ref in paired.items():
                if isolated and any(day+timedelta(days=x) in days for x in (-1,1)):
                    continue
                blocks[str(day.year)][daily[day]+daily[ref]] += 1
            return contrast(blocks)
        scores[rule] = dict(primary=compare_pairs(False), isolated=compare_pairs(True),
            calibration=tally(d for d in days if d.year==2022),
            anchors=tally(d for d in days if d.year!=2022), calendar=tally(daily),
            unmatched=tally(d for d in days if d.year!=2022 and d not in paired))
    return dict(sources=info, dates=len(days), multiple=sum(n>1 for n in days.values()),
                neighboring=sum(any(d+timedelta(days=x) in days for x in (-1,1)) for d in days),
                per_year={str(y):dict(days=sum(d.year==y for d in days),
                   listings=sum(v for d,v in days.items() if d.year==y)) for y in range(2017,2026)},
                hourly={k:dict(Counter(v)) for k,v in result['hourly'].items()}, rules=scores,
                admitted=0, attempted=0, provider_clusters=1)


if __name__ == '__main__':
    os.umask(0o077)
    root, out = map(Path,sys.argv[1:])
    days, paired, data, info = series(root)
    res = evaluate(days, paired, data)
    write_json(out/'decisions.json',res)
    write_json(out/'study.json',report(days, paired, res, info))
