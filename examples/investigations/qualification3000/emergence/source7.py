"""Offline counts from the OAIC July to December 2025 notification tables. No event claims."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from xml.etree import ElementTree as xml
from collections import Counter
import sys,json

PIN='18a1b7fecd908b97d112418ba6c6ca0b0b1b4cc6e3659c6dada4713c47063a57'

def check(ok):
    if not ok:raise ValueError('different source revision or inconsistent totals')

def extract(path):
    check(sha256(path.read_bytes()).hexdigest()==PIN)
    with ZipFile(path) as z:
        strings=[''.join(r.itertext()) for r in xml.fromstring(z.read('xl/sharedStrings.xml'))]
        def sheet(i):
            src=xml.fromstring(z.read('xl/worksheets/sheet%d.xml'%i))
            result={}
            for r in src.findall('.//{*}row'):
                values=[strings[int(v.text)] if c.get('t')=='s' else int(v.text)
                        for c in r if (v:=c.find('{*}v')) is not None]
                if values:result[int(r.get('r'))]=values
            return result
        monthly,detail,found,notified=map(sheet,(2,5,8,10))
    months=[4,10,16,22,28,34,39]
    sources=Counter()
    for i,j in zip(months,months[1:]):
        check(sum(monthly[k][1] for k in range(i+1,j))==monthly[i][1])
        for k in range(i+1,j):sources[monthly[k][0]]+=monthly[k][1]
    groups=[3,13,18]
    for i in groups:check(sources[detail[i][0]]==detail[i][1])
    check(detail[20]==detail[21] and detail[14][0]=='Cyber incident')
    intervals=[]
    for tab in [found,notified]:
        rows=[]
        for i in [4,9,14]:
            values=[tab[j][1] for j in range(i+1,i+5)]
            rows.append(dict(days=values,recorded=sum(values),outside_table=sources[tab[i][0]]-sum(values)))
        intervals.append(rows)
    return dict(sha256=PIN,notifications=monthly[39][1],monthly=[monthly[i][1] for i in months[:-1]],
      by_source=sources,specific=[detail[i][1] for i in groups],cyber_subset=detail[14][1],
      listed_children=[sum(detail[i][1] for i in range(lo,hi)) for lo,hi in [(4,13),(14,18),(19,22)]],
      duplicate_rows=[20,21],duplicate_count=detail[21][1],identify=intervals[0],notify=intervals[1],investigation_credit=0)

def verify(d):
    check(d['sha256']==PIN and sum(d['monthly'])==sum(d['by_source'].values())==d['notifications'])
    check(d['listed_children'][:2]==d['specific'][:2] and d['listed_children'][2]-d['duplicate_count']==d['specific'][2])
    for tab in ['identify','notify']:
        check(len(d[tab])==len(d['specific']))
        for s,r in zip(d['specific'],d[tab]):
            check(sum(r['days'])==r['recorded'] and s==r['recorded']+r['outside_table'] and r['outside_table']>=0)
    check(d['investigation_credit']==0)
    print('notifications',d['notifications'],'timing denominators',*[sum(v['recorded'] for v in d[k]) for k in ('identify','notify')])

if __name__=='__main__':
    out=Path(__file__).parent/'data/source.json'
    if len(sys.argv)>1:
        d=extract(Path(sys.argv[1]))
        if not out.exists():
            with out.open('x') as f:json.dump(d,f,indent=2);f.write('\n')
        check(d==json.loads(out.read_bytes()))
    verify(json.loads(out.read_bytes()))
