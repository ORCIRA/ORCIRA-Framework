"""Freeze held reference sample, transform current records and issue masked readings."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
from string import ascii_uppercase
from verify import parse,need
import sys,json,os

HERE=Path(__file__).resolve().parent
SOURCES=('scope','emergence','discovery','boundaries')
METHODS=('ordinary','structured')
VIEWS=('all','ordinary','structured','ordinary_less','structured_less')

def digest(p):return sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def text(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def h(x):return sha256(text(x).encode()).hexdigest()

def pins():
    for f in HERE.glob('*.sha256'):
        for line in f.read_text().splitlines():
            sig,name=line.split('  ')
            need(digest(HERE/name)==sig,'method drift '+name)

def seal(p,value,issue):
    out=value if isinstance(value,str) else text(value)+'\n'
    if issue:
        with p.open('x') as f:f.write(out)
    need(p.read_bytes()==out.encode(),'receipt changed '+p.name)

def versions(packet):
    state={a:b['text'] for a,b in packet['sources'].items()}
    used=set(state)
    need(len(packet['updates'])==2,'schedule')
    for u in packet['updates']:
        old,new=u['withdraws'],u['id']
        need(old in state and new not in used,'invalid withdrawal')
        del state[old]
        state[new]=u['text']
        used.add(new)
        yield dict(state)

def choose(p,e,rank):
    options=[]
    for i,state in enumerate(versions(p)):
        retired=p['updates'][i]['withdraws']
        for j,q in enumerate(p['claims']):
            old,new=q['key'][i:i+2]
            if not any(retired in row for row in old['sources']): continue
            target=new['answer']
            label='unknown' if target=='u' else ('stable' if old['answer']==target else 'changed')
            want=('unknown','changed','stable','changed','stable')[rank%5]
            options.append((want!=label,h(['10-select',e,i,j]),dict(kind=label,preferred=label==want,
                author_label=target,update=i+1,question=q['text'],records=state,question_index=j)))
    if not options:return None
    return min(options)[2]

def frame(paths):
    need(len(paths)==4,'four historical archives')
    base=[]; flow=[]; seen=set()
    for w,(name,p,prefix) in enumerate(zip(SOURCES,paths,('05','06','08','09')),6):
        summary=read(HERE.parent/name/'data/summary.json')['status']
        pin=summary['commitments']
        ledger=read(p/'register.json')
        held=read(p/'held.json')
        need(h(ledger)==pin['register'] and h(held)==pin.get('held',pin.get('hold')),'register or hold drift')
        index={row['slot']:row for row in ledger}
        need(len(index)==len(ledger)==100 and sum(r['status']=='held' for r in ledger)==len(held),'accounting')
        proposals=read(p/'proposals.json')
        included=0
        for k,reasons in held.items():
            row=index[h([prefix,k])]
            need(row['decision']==h(reasons) and reasons and row['status']=='held' and row['key'] is None and
                 row['attempts']==0 and row['type']=='constructed' and
                 row['rights'] in ('original fictional offline research','original synthetic offline research'),'held research only')
            if 'identity' in reasons: continue
            packet=proposals[k]
            need(h(packet)==row['author'] and h(packet['sources'])==row['exhibits'] and
                 h(packet['updates'])==row['schedule'],'evidence drift')
            refs=[r['text'] for r in packet['sources'].values()]+[u['text'] for u in packet['updates']]
            for value in refs:
                x=h(' '.join(value.split()).casefold())
                need(x not in seen,'copy')
                seen.add(x)
            base.append((h(['10-order',row['event']]),dict(event=row['event'],slot=row['slot'],family=row['family'],
                wave=w,rights=row['rights'],origin=row['author'],held_evidence='evidence' in reasons,
                org=packet['org'],day=packet['day'],interval=packet['interval']),packet))
            included+=1
        flow.append(dict(wave=w,total=len(index),held=len(held),excluded_identity=len(held)-included,eligible=included))
    need(len(base)==len({t[1]['event'] for t in base})==len({t[1]['org'].casefold() for t in base})==98,'repeat event')
    rows=[]
    for i,(_,meta,p) in enumerate(sorted(base)):
        chosen=choose(p,meta['event'],i)
        if chosen is not None:rows.append({**meta,**chosen})
    return dict(rows=rows,flow=flow,records_checked=len(seen),missing=len(base)-len(rows))

def letters(p,keys):
    seq=sorted(keys,key=lambda x:h(['10-display',p['event'],x]))
    need(len(seq)<=26 and set(seq)<=p['records'].keys(),'record scope')
    return dict(zip(ascii_uppercase,seq))

def render(p,keys,tag):
    lines=['@@ '+tag+' '+p['org']+' '+p['day']+' '+p['interval']+' UTC',p['question']]
    lines.extend(a+'. '+p['records'][v] for a,v in letters(p,keys).items())
    need(all('\n' not in s and '\r' not in s for s in lines),'line break')
    return '\n'.join(lines)

def issue_role(folder,tasks,guide,issue,recovery=False):
    if issue:folder.mkdir(mode=0o700)
    seal(folder/('RECOVER.md' if recovery else 'TASK.md'),guide,issue)
    seal(folder/'verify.py',(HERE/'verify.py').read_text(),issue)
    seal(folder/'views.txt','\n\n'.join(tasks)+'\n',issue)
    if not issue:return parse(folder)

def lead(i,m):return (i//2+METHODS.index(m))%2

def panels(d,sample,issue):
    rows=sample['rows']
    output=[{m:[] for m in METHODS} for _ in rows]
    for j,method in enumerate(METHODS):
        guide=(HERE/'TASK.md').read_text().replace('INSTRUCTION',(HERE/(method+'.txt')).read_text().strip())
        for block in range(2):
            ids=list(range(block,len(rows),2))
            for rep in range(2):
                role='P'+str(1+4*j+2*block+rep)
                ids.sort(key=lambda i:h(['10-items',block,rep,i]))
                order={f'F{z:03}':i for z,i in enumerate(ids,1)}
                tasks=[render(rows[i],rows[i]['records'],tag) for tag,i in order.items()]
                votes=issue_role(d/role,tasks,guide,issue)
                if issue: continue
                for tag,i in order.items():
                    p=rows[i]
                    lab,base,context,note=votes[tag]
                    labels=letters(p,p['records'])
                    def decode(s):return sorted(labels[c] for c in s if c!='-')
                    output[i][method].append(dict(label=lab,proof=decode(base),context=decode(context),
                        basis=note,role=role,lead=rep==lead(i,method)))
    return output

def subset(p,ballots,i,view):
    if view=='all':return list(p['records'])
    m=view.split('_')[0]
    proof=ballots[i][m][lead(i,m)]['proof'][:]
    if proof and view.endswith('_less'):
        proof.remove(min(proof,key=lambda k:h(['10-remove',p['event'],k])))
    return proof

def recover(d,sample,ballots,issue):
    rows=sample['rows']
    result=[{v:[] for v in VIEWS} for _ in rows]
    for r in range(10):
        name='R%02d'%(r+1)
        seq=sorted(range(len(rows)),key=lambda i:h(['10-blind',name,i]))
        order={f'Q{j:03}':(i,VIEWS[(r+i*(1+r//5))%5]) for j,i in enumerate(seq,1)}
        tasks=[render(rows[i],subset(rows[i],ballots,i,v),tag) for tag,(i,v) in order.items()]
        ratings=issue_role(d/name,tasks,(HERE/'RECOVER.md').read_text(),issue,True)
        if not issue:
            for tag,(i,v) in order.items():
                y,note=ratings[tag]
                result[i][v].append(dict(label=y,basis=note,role=name))
    return result

def main(mode,d,paths):
    pins()
    os.umask(0o077)
    sample=frame(paths)
    print('held',len(sample['rows']),'missing',sample['missing'],'versions',sample['records_checked'])
    if mode=='preview':return
    need(mode in ('issue','recover','finish','check'),'mode')
    seal(d/'sample.json',sample,mode=='issue')
    ballots=panels(d,sample,mode=='issue')
    if mode=='issue':return
    seal(d/'proof.json',ballots,mode=='recover')
    ratings=recover(d,sample,ballots,mode=='recover')
    if mode=='recover':return
    seal(d/'ratings.json',ratings,mode=='finish')
    print('matched proof and recovery commitments',h(ballots),h(ratings))

if __name__=='__main__':main(sys.argv[1],Path(sys.argv[2]),list(map(Path,sys.argv[3:])))
