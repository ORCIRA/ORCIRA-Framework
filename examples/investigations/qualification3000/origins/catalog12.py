"""Private local source screen. Export aggregate observations and source commitments only."""
from hashlib import sha256
from pathlib import Path
from collections import Counter
from datetime import datetime
import sys,unicodedata,json,re
SOURCE='fa76738a2ce9f3eb9d87f7202909af5830ddd996a0ad11d2558b3bead0762ddf'
OUTPUT=Path(__file__).parent/'data/catalog.json'

def require(ok,why):
    if not ok:raise ValueError(why)

def summary(names,days):
    c=Counter(names)
    d=Counter(zip(names,days))
    return dict(distinct=len(c),repeated=sum(n>1 for n in c.values()),additional=sum(n-1 for n in c.values()),
        max_reports=max(c.values()),same_day_groups=sum(n>1 for n in d.values()),
        same_day_additional=sum(v-1 for v in d.values()))

def extract(f):
    import pymupdf,pypdf
    require(sha256(f.read_bytes()).hexdigest()==SOURCE,'source edition')
    doc=pymupdf.open(f)
    alt=pypdf.PdfReader(f)
    require(len(doc)==len(alt.pages)==221,'page count')
    displayed=[];ids=[];days=[];names=[];status=Counter()
    def compact(s):return ''.join(s.casefold().split())
    for page,other in zip(doc,alt.pages):
        tables=page.find_tables().tables
        require(len(tables)==1 and tables[0].col_count==10,'table layout')
        rows=tables[0].extract()[1:]
        t=other.extract_text()
        dates=list(re.finditer(r'2025\s*[-−]\s*(\d+)\s*(\d\d-[A-Za-z]{3}-\d\d|-(?= - - - - - - - -))',t))
        status['unanchored']+=len(re.findall(r'2025\s*[-−]\s*(\d+)',t))
        require(len(dates)==len(rows),'number/date row count')
        for j,(match,row) in enumerate(zip(dates,rows)):
            number=compact(row[0])
            displayed.append(number)
            when=compact(row[1])
            require('2025-'+match[1]==number and match[2].casefold()==when,'row identity')
            if when=='-':
                require(all(v.strip()=='-' for v in row[1:]),'partial record')
                status['placeholder']+=1
                continue
            day=datetime.strptime(when,'%d-%b-%y').date()
            name=' '.join(row[2].casefold().split())
            segment=t[match.end():dates[j+1].start() if j+1<len(dates) else len(t)]
            status['independent_text']+=int(compact(name) in compact(segment))
            status['identifier_in_name']+=len(re.findall(r'2025\s*[-−]\s*\d+',name))
            require(name and day.year==2025,'name or year')
            ids.append(number);days.append(day);names.append(name)
    normalized=[' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',s))) for s in names]
    require(all(normalized),'empty after normalization')
    return dict(digest=SOURCE,pages=len(doc),displayed=len(displayed),all_unique=len(set(displayed)),pymupdf=pymupdf.VersionBind,pypdf=pypdf.__version__,
        rows=len(ids),distinct_numbers=len(set(ids)),days=len(set(days)),crosscheck=dict(status),
        exact=summary(names,days),normalized=summary(normalized,days),qualified=0)

def check(data):
    require(data['digest']==SOURCE and data['qualified']==0,'edition or credit')
    require(data['rows']+data['crosscheck']['placeholder']==data['displayed'],'placeholder count')
    require(data['distinct_numbers']<=data['rows'] and data['normalized']['distinct']<=data['exact']['distinct'],'bounds')
    for c in (data['normalized'],data['exact']):
        require(c['distinct']+c['additional']==data['rows'] and c['same_day_groups']<=c['same_day_additional']<=c['additional']
            and c['repeated']<=c['additional'],'accounting')
    require(data['crosscheck']['unanchored']-data['displayed']==data['crosscheck']['identifier_in_name'],'extra match')
    print('verified reporting-row count and repeated-name arithmetic')

if __name__=='__main__':
    if len(sys.argv)>1:
        record=extract(Path(sys.argv[1]))
        check(record)
        if sys.argv[2:]==['record']:
            with OUTPUT.open('x') as f:json.dump(record,f,indent=2);f.write('\n')
        if OUTPUT.exists():require(record==json.loads(OUTPUT.read_text()),'source comparison')
        print(record)
    else:check(json.loads(OUTPUT.read_text()))
