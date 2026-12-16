"""Supplementary repeat mapping with no paired report visible. Does not affect primary scores."""
import sys
from blind import json, packet, LANES, PAIRS, HERE, Path, require, validate
from collect import seal, verify, copy_new

def label(i):
    return next(k for k,lane in PAIRS[i].items() if LANES[lane][1]=='open')


def single(i):
    data=packet(i)
    trace=data.pop('traces')[label(i)]
    data['criteria']={q:c for q,c in data['criteria'].items() if any(s['q']==q for s in trace['visits'])}
    data['trace']=trace
    return data


def setup(root):
    for i in PAIRS:
        path=root/f'S{(i-1)%6+1}'
        path.mkdir(exist_ok=True,parents=True)
        (path/f'T{i}.json').write_text(json.dumps(single(i),ensure_ascii=False,indent=1))
        task=(HERE/'reader.txt').read_text().replace('Read packet.json.', 'Read each T<number>.json independently.').replace(
            'Write only review.json with top-level keys A and B, each an object with these fields.',
            'For each T<number>.json write one separate M<number>.json. Each output is a single object with these fields.')
        (path/'task.txt').write_text(task)


def capture(root):
    for i in PAIRS:
        path=root/f'S{(i-1)%6+1}'
        require(json.loads((path/f'T{i}.json').read_bytes())==single(i),'Changed input')
        r=json.loads((HERE/'reviews'/f'R{i:02}.json').read_bytes())
        r[label(i)]=json.loads((path/f'M{i}.json').read_bytes())
        validate(i,r)
    for i in PAIRS:
        copy_new(root/f'S{(i-1)%6+1}'/f'M{i}.json',HERE/'sensitivity'/f'M{i}.json')
    seal('sensitivity.sha256',(HERE/'sensitivity').glob('*.json'))


def report(out):
    from score import score_one, summarize, write_rows
    verify('sensitivity.sha256')
    rows=[]
    repeated=[]
    for i in PAIRS:
        k=label(i)
        lane=PAIRS[i][k]
        r=json.loads((HERE/'reviews'/f'R{i:02}.json').read_bytes())
        x=score_one(lane,r[k])
        r[k]=json.loads((HERE/'sensitivity'/f'M{i}.json').read_bytes())
        validate(i,r)
        y=score_one(lane,r[k])
        repeated.append(y)
        for j in range(5):
            for phase in range(-1,3):
                def get(run):
                    if phase==-1:
                        return run['plans'][j]['opening']
                    s=run['reports'][phase]['scores'][j]
                    return s['a'].upper() if s['inferred'] else s['a']
                a,b=get(x),get(y)
                rows.append(dict(case=x['case'],lane=lane,number=j+1,phase=phase,primary=a,repeat=b,
                                 exact=a==b,verdict_agreement=a.lower()==b.lower()))
    result=dict(repeat=summarize(repeated),opening_agree=sum(r['phase']==-1 and r['exact'] for r in rows),
                report_agree=sum(r['phase']>=0 and r['verdict_agreement'] for r in rows),
                grade_agree=sum(r['phase']>=0 and r['exact'] for r in rows))
    write_rows(out/'sensitivity.csv',rows)
    (out/'sensitivity.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    {'setup':setup,'capture':capture,'report':report}[sys.argv[1]](Path(sys.argv[2]))
