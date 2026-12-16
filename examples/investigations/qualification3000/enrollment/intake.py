"""Intake and blind projection. Restricted keys stay outside the repository."""
from pathlib import Path
from hashlib import sha256
from itertools import chain
from collections import Counter
import csv,json,shutil,sys,os
from check import parse,need
from reader import digest,review_receipt,present

HERE=Path(__file__).resolve().parent
AUTHORS='ABCDEFGH'
BATCHES=8

def compact(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()

def commit(value):
    return sha256(compact(value)).hexdigest()

def rank(p):
    return sha256(('ORCIRA-Q3K-SIM-1|'+p['code']).encode()).hexdigest()

def store(dest,value):
    with dest.open('x') as f:
        json.dump(value,f,ensure_ascii=False,indent=2)
        f.write('\n')

def check_files():
    for pin in ['registration.sha256','reader.sha256']:
        for line in (HERE/pin).read_text().splitlines():
            sig,file=line.split('  ')
            need(digest(HERE/file)==sig,'registration changed '+file)

def read(path):
    return json.loads(path.read_bytes())

def author_packets(sealed):
    cases=[]
    for letter in AUTHORS:
        source=sealed/'authored'/(letter+'.txt')
        packets=parse(source)
        need(all(p['code'][0]==letter for p in packets),'wrong author group')
        cases.extend(packets)
    return sorted(cases,key=rank)

def projection(p,tag):
    return dict(id=tag,org=p['org'],day=p['day'],interval=p['interval'],alert=p['alert'],
                claims=[q['text'] for q in p['claims']],sources=p['sources'],updates=p['updates'])

def run_copy(work,sealed):
    check_files()
    for letter in AUTHORS:
        folder=work/'author'/letter
        for file in ('AUTHOR.md','check.py'):
            need(digest(folder/file)==digest(HERE/file),'author instructions changed')
        src=folder/'cases.txt'
        target=sealed/'authored'/(letter+'.txt')
        parse(src)
        if not target.exists():
            with target.open('xb') as f:
                f.write(src.read_bytes())
        need(digest(target)==digest(src),'frozen packet changed')
    cases=author_packets(sealed)
    roster=[]
    for i,p in enumerate(cases):
        tag='R%03d'%(i+1)
        packet=projection(p,tag)
        roster.append(dict(id=tag,role='R'+str(i%BATCHES+1),position=p['code'],order=rank(p),
                           author=commit(p),visible=commit(packet),key=commit(p['claims'])))
    store(sealed/'author-lock.json',roster)
    for j in range(BATCHES):
        folder=work/'reader'/('R'+str(j+1))
        folder.mkdir(mode=0o700)
        batch=[projection(p,x['id']) for p,x in zip(cases,roster) if x['role']==folder.name]
        for f in ['READER.md','reader.py','check.py']:
            shutil.copyfile(HERE/f,folder/f)
        (folder/'alerts.txt').write_text('\n\n'.join(present(p,False) for p in batch)+'\n')
        store(folder/'packet.json',batch)
    print('Packet commitment',commit(roster),'cases',len(roster),'objectives',sum(len(p['claims']) for p in cases))

def audit_input(sealed):
    check_files()
    packets=author_packets(sealed)
    roster=read(sealed/'author-lock.json')
    need(len(packets)==len(roster)==120,'invalid roster')
    for i,(x,p) in enumerate(zip(roster,packets)):
        need(x==dict(id='R%03d'%(i+1),role='R'+str(i%BATCHES+1),position=p['code'],order=rank(p),
            author=commit(p),visible=commit(projection(p,x['id'])),key=commit(p['claims'])),'incorrect projection')
    return {x['id']:p for x,p in zip(roster,packets)}

def seal_readers(work,sealed):
    cases=audit_input(sealed)
    manifest={}
    for j in range(BATCHES):
        role='R'+str(j+1)
        folder=work/'reader'/role
        for f in ['READER.md','reader.py','check.py']:
            need(digest(HERE/f)==digest(folder/f),'reader input changed '+f)
        batch=[projection(p,k) for i,(k,p) in enumerate(cases.items()) if i%BATCHES==j]
        need(batch==read(folder/'packet.json'),'packet changed')
        need((folder/'alerts.txt').read_text()=='\n\n'.join(present(p,False) for p in batch)+'\n','changed alert')
        review_receipt(folder)
        target=sealed/'verification'/role
        target.mkdir(mode=0o700,exist_ok=True)
        for f in ['opening.txt','locked','review.txt','packet.json','alerts.txt']:
            if not (target/f).exists():
                shutil.copyfile(folder/f,target/f)
            need(digest(target/f)==digest(folder/f),'receipt changed')
        manifest[role]={k.name:digest(k) for k in sorted(target.iterdir())}
    store(sealed/'reader-lock.json',manifest)
    print('Reading commitment',commit(manifest))

if __name__=='__main__':
    os.umask(0o077)
    fn={'prepare':run_copy,'seal':seal_readers}[sys.argv[1]]
    fn(*map(Path,sys.argv[2:]))
