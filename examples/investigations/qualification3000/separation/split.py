"""Blind the enrollment split by holding back keys, labels, aliases and prior decisions."""
import sys, os, json, hashlib
from pathlib import Path
from rating import check

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'origins'))
from intake12 import history, text_packet, read, require, commit, registry, lin

WAVES=(3,4,5,6,7,8,9,11,12)


def inventory(args):
    dirs=dict(zip(WAVES,args,strict=True))
    stage,prior=history(*args[:-1])[4:]
    final=args[-1]
    earlier=read(HERE.parent/'origins/data/carry.json')
    suspended=set(read(final/'reopen.json'))
    require(suspended<=prior.keys(),'reopen membership')
    retained={k:v for k,v in prior.items() if k not in suspended}
    retained.update({'12-'+k:v for k,v in read(final/'provisional.json').items()})
    for key,rows,n in [('first',stage,100),('reserve',retained,93)]:
        require(len(rows)==n and commit(sorted(commit(v) for v in rows.values()))==earlier[key+'_commitment'],'historical identity')
    require(not set(stage)&set(retained),'repeated key')
    inventory={**stage,**retained}
    warnings=[tuple(v) for w,d in dirs.items() if w>=7 for v in read(d/'overlap.json')['warnings']]
    require(len(warnings)==len(set(warnings))==41,'explicit links')
    proposals={w:read(d/'proposals.json') for w,d in dirs.items() if w>3}
    proposals[3]=stage
    def fingerprint(p):
        return (commit(text_packet(p)),registry.normalize(p['org']),registry.normalize(p['alert']),
                registry.normalize(p['mechanism']),commit(p['sources']),commit(p['updates']))
    occupied=[set(col) for col in zip(*(fingerprint(v) for v in inventory.values()))]
    require(all(len(z)==193 for z in occupied),'duplicate active alias')
    views={}
    for w,i,j in warnings:
        require(j in stage and i in proposals[w],'missing endpoint')
        require(f'{w:02}-{i}' not in retained,'active cross-boundary warning')
        p=proposals[w][i]
        require(fingerprint(p)[0] not in occupied[0], 'reused active proposal under alias')
        views[(w,i,j)]=(p,stage[j])
    return stage,retained,views


def profile(x):
    t=text_packet(x)
    return '\n'.join(['Account '+t['summary'],*t['records']])


def render(label, keys, cases, paired=False):
    mapping={};body=[]
    for key in sorted(keys,key=lambda k:commit([label,'order',k])):
        code=commit(['boundary-13',label,key])[:12]
        require(code not in mapping,'opaque collision')
        mapping[code]=key
        items=cases[key] if paired else [cases[key]]
        body.append('## '+code+'\n'+'\n\n'.join(profile(p) for p in sorted(items,key=lambda x:commit([label,code,x['org']]))))
    task='PAIR.md' if paired else 'FAMILY.md'
    return mapping,{'accounts.txt':('\n\n'.join(body)+'\n').encode(),task:(HERE/task).read_bytes(),'check.py':(HERE/'rating.py').read_bytes()}


def save(file, raw, issue):
    if issue:
        with file.open('xb') as f:f.write(raw)
    else:
        require(file.read_bytes()==raw,'record drift '+file.name)


def publish(root, bank, issue, phase):
    manifest={}
    if issue:root.mkdir(exist_ok=True,mode=0o700)
    for label,(mapping,files) in bank.items():
        folder=root/label
        if issue:folder.mkdir(mode=0o700)
        for name,value in files.items():
            save(folder/name,value,issue)
            manifest[label+'/'+name]=hashlib.sha256(value).hexdigest()
    save(root/(phase+'.json'),json.dumps(manifest,sort_keys=True).encode(),issue)
    return {k:v[0] for k,v in bank.items()}


def assignments(root,args,issue=False):
    a,b,p=inventory(args)
    allcases={**a,**b}
    bank={}
    for panel in 'LM':
        ids=sorted(allcases,key=lambda k:commit([panel,'allocate',k]))
        for i in range(4):
            label=panel+str(i)
            bank[label]=render(label,ids[i::4],allcases)
    for label in ['P','Q']:bank[label]=render(label,p,p,True)
    return publish(root,bank,issue,'design')


def collect(root, mapping, issue, label):
    records={};digests={}
    for lane,links in mapping.items():
        folder=root/lane
        rows=check(folder)
        require(list(rows)==list(links),'incomplete submissions')
        digests[lane]=hashlib.sha256((folder/'decisions.txt').read_bytes()).hexdigest()
        votes=records.setdefault(lane[0],{})
        for k,v in rows.items():
            original=links[k]
            require(original not in votes,'duplicate review')
            votes[original]=v
    save(root/(label+'.json'),json.dumps(digests,sort_keys=True).encode(),issue)
    return records


def clear(r):
    return r==['X','certain']


def referrals(root,args,issue=False):
    mapping=assignments(root,args)
    votes=collect(root,mapping,issue,'reviews')
    opening,reserve,_=inventory(args)
    chosen=set()
    for group,want in [(opening,True),(reserve,False)]:
        for k in group:
            if any(r[-1]!='certain' or (r[0]=='X')==want for r in (votes[panel][k] for panel in 'LM')):
                chosen.add(k)
    concerns=chosen.copy()
    for group in (opening,reserve):
        others=sorted(group.keys()-concerns,key=lambda k:commit(['control',k]))
        chosen.update(others[:(len(others)+9)//10])
    bank={label:render(label,chosen,{**opening,**reserve}) for label in ['U','V']}
    return votes,concerns,publish(root,bank,issue,'referrals')


if __name__=='__main__':
    os.umask(0o077)
    root,*args=map(Path,sys.argv[2:])
    if sys.argv[1]=='prepare':print({k:len(v) for k,v in assignments(root,args,True).items()})
    elif sys.argv[1]=='adjudicate':
        _,_,views=referrals(root,args,True)
        print({k:len(v) for k,v in views.items()})
    else:raise ValueError('unknown mode')
