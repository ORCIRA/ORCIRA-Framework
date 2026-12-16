"""Isolated adjudication of conflicting reference decisions. Mask both origins."""
from intake import *
from collections import defaultdict
from comparison import compare_all
from judge import inspect
from reader import review_receipt
import copy

PANELS=4
FILES=['ADJUDICATOR.md','check.py','reader.py','judge.py']

def check_lock(sealed):
    for pin in ['resolution.sha256','judge.sha256','comparison.sha256']:
        for line in (HERE/pin).read_text().splitlines():
            expected,file=line.split('  ')
            need(digest(HERE/file)==expected,'method drift '+file)
    before=read(sealed/'pre-evidence.sha256.json')
    for role,sig in before.items():
        need(sig==digest(sealed/'verification'/role/'opening.txt'),'reader planning changed')
    need(len(before)==8,'missing pre-evidence lock')

def reconcile(sealed):
    check_lock(sealed)
    _,issues=compare_all(sealed)
    readings={}
    for role in read(sealed/'reader-lock.json'):
        _,entries=review_receipt(sealed/'verification'/role)
        readings.update(entries)
    panels=[dict(opening=[],evidence=[]) for _ in range(PANELS)]
    original=audit_input(sealed)
    consensus=copy.deepcopy(original)
    # A common exact sufficient set may be retained. All other differences stay visible.
    for k,p in consensus.items():
        for q,r in zip(p['claims'],readings[k]):
            for x,y in zip(q['key'],r['key']):
                x['sources']=sorted(set(x['sources'])&set(y['sources']))
    for i,k in enumerate(sorted(issues,key=lambda z:commit(['recheck',z]))):
        p=original[k]
        panel=panels[i%PANELS]
        section={s:p[s] for s in ['org','day','interval','alert']}
        record=dict(section,id=k,sources=p['sources'],updates=p['updates'],issues=[])
        for item in issues[k]:
            no=item['number']
            tag=k+'.'+str(no)
            q=p['claims'][no-1]
            r=readings[k][no-1]
            problems=item['issues']
            if 'discovery' in problems:
                panel['opening'].append(dict(section,id=tag,text=q['text']))
            if any(e!='discovery' for e in problems):
                phases=[]
                for phase,(x,y) in enumerate(zip(q['key'],r['key'])):
                    choices={v['answer']+':'+s for v in [x,y] for s in (v['sources'] or ['-'])}
                    phases.append(sorted(choices,key=lambda t:commit(['initial-judge',tag,phase,t])))
                record['issues'].append(dict(id=tag,text=q['text'],options=phases))
        if record['issues']:
            panel['evidence'].append(record)
    return panels,consensus

def show(panel):
    return '\n'.join(f"{r['id']} | {r['org']} {r['day']} {r['interval']} UTC | {r['alert']} | {r['text']}" for r in panel['opening'])+'\n'

def prepare(work,sealed):
    panels,_=reconcile(sealed)
    manifest={}
    for i,b in enumerate(panels,1):
        d=work/f'J{i}'
        d.mkdir(mode=0o700)
        store(d/'packet.json',b)
        (d/'alerts.txt').write_text(show(b))
        for file in FILES:
            shutil.copyfile(HERE/file,d/file)
        manifest[d.name]={p.name:digest(p) for p in sorted(d.iterdir())}
        print(d.name,len(b['opening']),len(b['evidence']),sum(len(r['issues']) for r in b['evidence']))
    store(sealed/'judges-input.json',manifest)

def capture(work,sealed):
    panels,_=reconcile(sealed)
    expected=read(sealed/'judges-input.json')
    for i,b in enumerate(panels,1):
        d=work/f'J{i}'
        for name,sig in expected[d.name].items():
            need(sig==digest(d/name),'changed assigned material')
        for file in FILES:
            need(digest(HERE/file)==digest(d/file),'adjudicator method change')
        need(b==read(d/'packet.json') and show(b)==(d/'alerts.txt').read_text(),'changed review packet')
        inspect(d)
        target=sealed/'crosscheck'/d.name
        target.mkdir(exist_ok=True)
        for name in ['opening.txt','rulings.txt','locked','packet.json']:
            if not (target/name).exists():
                shutil.copyfile(d/name,target/name)
            need(digest(d/name)==digest(target/name),'adjudication changed')
    archive={}
    for i in range(1,1+PANELS):
        d=sealed/'crosscheck'/f'J{i}'
        archive[d.name]={p.name:digest(p) for p in sorted(d.iterdir())}
    store(sealed/'judges-lock.json',archive)

def apply(sealed):
    panels,cases=reconcile(sealed)
    manifest=read(sealed/'judges-lock.json')
    stats=Counter()
    held=defaultdict(set)
    for i,b in enumerate(panels,1):
        d=sealed/'crosscheck'/f'J{i}'
        need(manifest[d.name]=={p.name:digest(p) for p in sorted(d.iterdir())},'adjudication drift')
        need(b==read(d/'packet.json'),'wrong packet')
        openings,rulings=inspect(d)
        for tag,v in openings.items():
            k,no=tag.split('.')
            rating=v['opening']
            stats['opening_'+rating]+=1
            if rating=='hold':
                held[k].add('ambiguous opening')
            else:
                cases[k]['claims'][int(no)-1]['opening']=rating
        for tag,v in rulings.items():
            k,no=tag.split('.')
            if v['hold']:
                stats['ruling_hold']+=1
                held[k].add('disputed scope or key')
            else:
                stats['ruling_resolved']+=1
                cases[k]['claims'][int(no)-1]['key']=v['key']
    for k,p in cases.items():
        if sum(q['opening']=='a' for q in p['claims'])<2:
            held[k].add('opening denominator')
        changed=same=0
        for idx,u in enumerate(p['updates']):
            hits=0
            for q in p['claims']:
                before,after=q['key'][idx:idx+2]
                if not before['sources'] or not after['sources']:
                    held[k].add('no agreed evidence')
                    continue
                lost=all(u['withdraws'] in s for s in before['sources'])
                fresh=all(u['id'] in s for s in after['sources'])
                if before['answer']!=after['answer']:
                    changed+=1
                    if not (lost or fresh):
                        held[k].add('unexplained change')
                elif lost and fresh:
                    same+=1
                hits+=int(lost or fresh)
            if not hits:
                held[k].add('immaterial correction')
        if not changed or not same:
            held[k].add('revision design')
    return cases,dict(stats),{k:sorted(v) for k,v in held.items()}

if __name__=='__main__':
    from collections import defaultdict
    os.umask(0o077)
    {'prepare':prepare,'seal':capture}[sys.argv[1]](*map(Path,sys.argv[2:]))
