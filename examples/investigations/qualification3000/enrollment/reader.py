"""Two-pass reader interface. Separation is procedural. No answer key is present."""
import json,sys,hashlib,re
from pathlib import Path
from check import verdict,need

def opening(path,cases):
    rows=[s.split() for s in path.read_text().splitlines() if s.strip()]
    need(len(rows)==len(cases),'opening case count')
    for (name,x),p in zip(rows,cases):
        need(name==p['id'] and len(x)==len(p['claims']) and set(x)<=set('ae'),'opening for '+p['id'])
    return dict(rows)

def reviews(path,cases):
    raw=[s.strip() for s in path.read_text().splitlines() if s.strip()]
    result={}
    for p in cases:
        i=p['id']
        need(raw and raw.pop(0).split()==['@',i],'expected '+i)
        result[i]=[]
        stages=[set(p['sources'])]
        for u in p['updates']:
            stages.append((stages[-1]-{u['withdraws']})|{u['id']})
        for idx in range(len(p['claims'])):
            need(raw,'missing review')
            a,b,c,quality,note=[v.strip() for v in raw.pop(0).split('|')]
            need(quality in {'flag','ok'} and len(note)>9,'missing note for '+i)
            try:
                keys=[verdict(k,l) if k!='u:-' else {'answer':'u','sources':[]}
                      for k,l in zip([a,b,c],stages)]
            except Exception as e:
                raise ValueError(f'{i} objective {idx+1}: {e}') from e
            result[i].append(dict(key=keys,quality=quality,note=note))
    need(not raw,'unexpected extra review')
    return result

def present(p,full):
    text=[p['id']+' | '+p['org']+' | '+p['day']+' '+p['interval']+' UTC',p['alert']]
    text.extend(f'{i}. {line}' for i,line in enumerate(p['claims'],1))
    if full:
        text.extend(k+' ['+v['label']+'] '+v['text'] for k,v in p['sources'].items())
        text.extend(u['id']+' replaces '+u['withdraws']+' in full. '+u['text'] for u in p['updates'])
    return '\n'.join(text)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def review_receipt(folder):
    cases=json.loads((folder/'packet.json').read_bytes())
    plan=opening(folder/'opening.txt',cases)
    need((folder/'locked').read_text()==digest(folder/'opening.txt'),'opening changed')
    return plan,reviews(folder/'review.txt',cases)

if __name__=='__main__':
    if sys.argv[1]=='open':
        cases=json.loads(Path('packet.json').read_bytes())
        opening(Path('opening.txt'),cases)
        code=digest(Path('opening.txt'))
        if not Path('locked').exists():
            with Path('locked').open('x') as f:
                f.write(code)
        need(Path('locked').read_text()==code,'opening changed')
        for p in cases:
            print(present(p,True)+'\n')
    elif sys.argv[1]=='check':
        plan,readings=review_receipt(Path.cwd())
        print('Recorded',len(plan),'packets and',sum(len(x) for x in readings.values()),'objectives')
    else:
        sys.exit('open or check')
