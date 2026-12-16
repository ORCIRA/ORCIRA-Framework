"""Carry earlier warnings forward and apply both endpoints of a new reuse flag."""
from field import *
from roster import reserve_check
import re,unicodedata
screen=module('screen',HERE.parent/'distinction/origin_check.py')
def normalize(s):
    return ' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',s).casefold()))
def identity(p,provider):
    scope=[p['org'],p['day'],p['interval']]
    rec=[dict(id=k,sha256=pin(v)) for k,v in sorted(p['sources'].items())]
    updates=[dict(id=v['id'],withdraws=v['withdraws'],sha256=pin(v)) for v in p['updates']]
    return dict(event=pin(['event',scope,normalize(p['mechanism'])]),organization=pin(['org',normalize(p['org'])]),
                template=pin(['mechanism',normalize(p['mechanism'])]),exhibit_set=pin([rec,updates]),
                family=pin(['wave17-author',p['code'][0]]),provider=provider,packet=pin(p),key=pin(p['claims']),
                rights='offline synthetic research',split='development')
def origins(root,intake,prior,history):
    v=load(intake/'similarity.json')
    need(digest((intake/'similarity.json').read_bytes())=='6b03023dfc77fcd2934e3df0f9c58ee5469773305d476923ba11413cfff3a5f3','matrix changed')
    bank=load(prior/'updated.json')
    old=load(history/'eligibility-v2.json')
    need(pin(bank)==v['history'] and pin(old)==load(BASE/'data/eligibility-v2.json')['receipt'],'historical decisions')
    t=load(prior/'trace.json')
    need(digest((prior/'trace.json').read_bytes())=='a75802239bdf8c18fb2efeb44ee7f88a2b53a611e61aeb8231e916686d2789e6','trace')
    old_by_fp={k['evidence']:k['event'] for k in t.values()}
    receipts={};votes={}
    for lane in ('I1','I2','I3'):
        for f in ('LINK.md','index.txt','new.txt','records.json','check_links.py'):
            need((root/lane/f).read_bytes()==(intake/lane/f).read_bytes(),'screen delivery changed')
        votes.update(screen.check(root/lane))
        receipts[lane]=digest((root/lane/'decisions.txt').read_bytes())
    need(len(votes)==120 and votes.keys()==v['checks'].keys()==v['related'].keys(),'incomplete origin screen')
    flags=set();linked=set();edges=set()
    for k,(grade,refs) in votes.items():
        if grade!='distinct' or v['checks'][k] or v['related'][k]:flags.add(k)
        for a in refs+v['related'][k]:
            edges.add(tuple(sorted((k,a))))
            if a in votes:flags.add(a)
            elif a in v['aliases']:linked.add(v['aliases'][a])
    touched={old_by_fp[k] for k in linked if k in old_by_fp}
    decisions={n:dict(event=d['event'],earlier=d['holds'],implicated=d['event'] in touched)
               for n,d in old['decisions'].items()}
    need(sum(d['implicated'] for d in decisions.values())==len(touched),'opening identity')
    rows=records(root)
    ids={n:identity(p,load(root/'exclude-from-final.json')['provider'][0]) for n,p in rows.items()}
    reserve_check(ids.values(),[])
    need(not set(old_by_fp.values())&{i['event'] for i in ids.values()},'repeated event')
    need(len({ids[n]['organization'] for n in ids})==len(rows),'repeated organization')
    holds={n for n in rows if f'T{n-100:03}' in flags}
    stats=dict(automatic=sum(bool(v['checks'][k] or v['related'][k]) for k in votes),
          judgments=Counter(g for g,r in votes.values()),all_flagged=len(flags),batch_flagged=len(holds),
          prior=Counter(bank['snapshots'][p]['status'] for p in linked),opening_new_holds=sum(d['implicated'] and not d['earlier'] for d in decisions.values()))
    save(root/'origin-ledger.json',dict(receipts=receipts,screen=stats,flags=sorted(flags),links=sorted(edges),affected=sorted(linked),
         original=decisions,development=ids,blocked_providers=load(root/'exclude-from-final.json')['provider']))
    return holds,stats
if __name__=='__main__':
    os.umask(0o077)
    print(origins(*map(Path,sys.argv[1:]))[1])
