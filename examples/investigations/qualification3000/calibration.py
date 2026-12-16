"""Verify frozen inputs, execute disjoint slices and recombine without double counting."""
import csv
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from guide_frame import require,digest


def verify():
    for manifest in ['inputs.sha256','plan.sha256']:
        for line in (HERE/manifest).read_text().splitlines():
            sha,file=line.split()
            require(digest(HERE/file)==sha,'Input drift '+file)


def summarize(records):
    frequency=Counter(x['shape'] for x in records)
    n=len(records)
    return dict(n=n,patterns=len(frequency),most_common=max(frequency.values()),
      singletons=sum(v==1 for v in frequency.values()),rows=sum(x['rows'] for x in records),
      alerts=sum(x['alerts'] for x in records),all_marked=sum(x['marked']==x['alerts'] for x in records),
      multi_alert=sum(x['alerts']>1 for x in records),
      substituted_changed=sum(x['unitFlip'] for x in records),
      raw_pass=sum(x['raw']=='pass' for x in records),grouped_pass=sum(x['grouped']=='pass' for x in records),
      distinct_representations=sum(x['receipt']!=x['compactReceipt'] for x in records),qualified=0)


def replay(out):
    verify()
    sample=json.loads((HERE/'data/guide-calibration.json').read_text())
    data=sample.pop('sample')
    require(len(data)==3000 and [x['ordinal'] for x in data]==list(range(1,3001)),'Input panel')
    with TemporaryDirectory() as folder:
        def run(start):
            end=start+249
            subprocess.run(['node',HERE/'guide_replay.mjs',folder,str(start),str(end)],check=True)
            rows=json.loads((Path(folder)/f'checks-{start}-{end}.json').read_text())
            require([x['ordinal'] for x in rows]==list(range(start,end+1)),'Missing cases')
            return rows
        jobs=int(os.environ.get('ORCIRA_WORKERS','4'))
        require(1<=jobs<=6,'Expected 1 to 6 local workers')
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            receipts=[row for part in pool.map(run,range(1,3001,250)) for row in part]
        for i in [1,2]:
            f=Path(folder)/f'example-{i}.json'
            (out/f.name).write_bytes(f.read_bytes())
    for item,r in zip(data,receipts,strict=True):
        require(item['summary']==[r[k] for k in ('rows','alerts','marked','entityTypes')],'Wrong row')
        require(r['unitFlip']==(r['alerts']==1 and r['rows']>1),'Incorrect substitution')
        require(r['shape']==hashlib.sha256(json.dumps(item['groups'],separators=(',',':')).encode()).hexdigest(),'Shape mismatch')
    report=dict(source=sample,classification='Calibration only',
        nested=[summarize(receipts[:n]) for n in (100,500,2500,3000)],
        exceptions=[x for x in receipts if x['raw']!='pass'])
    (out/'guide.json').write_text(json.dumps(report,indent=2)+'\n')
    with (out/'guide-receipts.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=[k for k in receipts[0] if k!='failure'],extrasaction='ignore',lineterminator='\n')
        writer.writeheader()
        writer.writerows(receipts)
    print(report['nested'][-1])


if __name__=='__main__':
    replay(Path(sys.argv[1]))
