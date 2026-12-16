"""Fully separated reader, semantic and identity projections. Keys stay with custodian."""
from dossiers import *
import lineage as lin
from lineage_reader import validate
from intake import audit_input
from itertools import combinations,product
from collections import defaultdict
import registry

def earlier(first,h4,s5):
    rows,refs=lin.legacy()
    p=list(audit_input(first).values())
    last=read(h4/'proposals.json')
    require(len(last)==21 and commit(last)==read(h4/'proposal-lock.json')['proposed'],'last panel drift')
    old={f'L{i:03}':v for i,v in enumerate(p+list(last.values()),188)}
    added=read(s5/'proposals.json')
    require(len(added)==64 and commit(added)==read(s5/'author-lock.json')['proposals'],'intake drift')
    old.update({f'L{i:03}':v for i,v in enumerate(added.values(),329)})
    codes={f'L{i:03}':'04-'+k for i,k in enumerate(last,308)}
    codes.update({f'L{i:03}':'05-'+k for i,k in enumerate(added,329)})
    require(len(rows)+len(old)==392,'prior records')
    return rows,refs,old,codes

def prior_selection(h4,s5):
    a=read(h4/'provisional.json')
    b=read(s5/'provisional.json')
    require(commit(a)==read(h4/'consensus.json')['receipt'] and commit(b)==read(BASE.parent/'elicitation/data/intake.json')['status']['keys_commitment'],'changed reserve')
    result={'04-'+k:v['packet'] for k,v in a.items()}
    result.update({'05-'+k:v for k,v in b.items()})
    require(len(result)==13 and not read(s5/'reopen.json'),'wrong prior reserve')
    return result

def text_packet(p):
    return dict(summary=' / '.join(p[k] for k in ['org','mechanism','alert']),alert=p['alert'],
                records=[v['text'] for v in p['sources'].values()]+[v['text'] for v in p['updates']])

def frame(cases,first,h4,s5):
    legacy,refs,old,prior_codes=earlier(first,h4,s5)
    complete={**old,**cases}
    rows={**legacy,**{k:text_packet(p) for k,p in complete.items()}}
    fv={k:lin.features(r) for k,r in rows.items()}
    signatures={k:lin.shape(p) for k,p in complete.items()}
    pairs=[]
    for i,j in [*combinations(sorted(cases),2),*product(sorted(cases),sorted([*legacy,*old]))]:
        row=lin.similarity(fv[i],fv[j])
        def same(field):
            return j in complete and registry.normalize(cases[i][field])==registry.normalize(complete[j][field])
        grams=fv[i]['grams']&fv[j]['grams']
        row.update(left=i,right=j,same_org=same('org'),same_cause=same('mechanism'),
                   same_shape=signatures[i]==signatures.get(j),plain=sum('#' not in t for t in grams))
        row['hold']=any(v for k,v in row.items() if k.startswith('same_'))
        row['cue']=row['hold'] or row['plain']>0 or row['words']>=.24
        pairs.append(row)
    return rows,refs,prior_codes,pairs

def identities(root,cases,first,h4,s5,issue):
    rows,refs,codes,pairs=frame(cases,first,h4,s5)
    lock(root/'identity-input.json',dict(legacy=refs,incoming=commit(cases),rows=commit(rows),pairs=commit(pairs),prior_codes=codes),issue)
    for role in ['I1','I2']:
        # Replace the number-only phrase cue by plain phrases, preserving full pair data.
        ranking=[dict(p,phrases=p['plain']) for p in pairs]
        files={f:(EN/f).read_text() for f in ['LINEAGE.md','CHECKER.md','lineage_reader.py','check.py']}
        files['CHECKER.md']=files['CHECKER.md'].replace('120 new',str(len(cases))+' new').replace('an earlier development inventory','392 prior research examples')+"""
Check every R alert against the whole frame and each other, including actual evidence using the supplied reader. Do not assume cues are exhaustive. Use only offline material. A comparison cue here uses shared four-word phrases free of numeric placeholders. Hold any R case whose primary mechanism is an earlier first-stage theme of account activity and identity attribution, outages and recovery, software release artifacts, endpoint use versus presence, transaction consistency, privacy from accidental visibility, physical custody or telemetry reliability. Incidental overlap alone is fine. Prior examples L308 to L392 may share a broad topic because they belong to this same final reserve but must not be the same event, disguised retelling, causal template or organization. No attack instructions or technical investigation. You are assessing reuse only.
"""
        files['frame.txt']=lin.packet(rows,ranking,role)
        send(root/role,files,issue)
        lock(root/role/'evidence.json',rows,issue)
    return rows,pairs,codes

def evidence_readers(root,cases,issue):
    for panel in 'YZ':
        for lane,ids in roster(cases,panel):
            batch=[projection(cases[k],k) for k in ids]
            files={f:(EN/f).read_text() for f in ['READER.md','reader.py','check.py']}
            files['alerts.txt']='\n\n'.join(present(p,False) for p in batch)+'\n'
            send(root/lane,files,issue)
            lock(root/lane/'packet.json',batch,issue)

def readings(root,cases,issue):
    evidence_readers(root,cases,False)
    out=defaultdict(list)
    sig={}
    for panel in 'YZ':
        for lane,ids in roster(cases,panel):
            d=root/lane
            o,r=review_receipt(d)
            sig[lane]={k:digest(d/k) for k in ['opening.txt','locked','review.txt']}
            require(list(o)==ids==list(r),'incomplete reader')
            for k in ids: out[k].append((o[k],r[k]))
    require(len(out)==len(cases) and all(len(v)==2 for v in out.values()),'two readers')
    lock(root/'readers.json',sig,issue)
    return out

def lineage(root,cases,first,h4,s5,issue):
    rows,pairs,codes=identities(root,cases,first,h4,s5,False)
    reviews=[validate(root/lane/'decisions.txt',rows) for lane in ['I1','I2']]
    lock(root/'lineage.json',reviews,issue)
    holds=set()
    for p in pairs:
        if p['hold']: holds.update([p['left'],p['right']])
    for panel in reviews:
        for k,d in panel.items():
            if d['rating']!='clear':
                holds.add(k)
                holds.update(d['related'])
    old={codes[k] for k in holds if k in codes}
    earlier_provisional=prior_selection(h4,s5)
    affected=old&set(earlier_provisional)
    holds.update(read(root/'names.json')['held'])
    result=dict(comparisons=len(pairs),prior=392,within=len(cases)*(len(cases)-1)//2,automated=sum(p['hold'] for p in pairs),
                cues=sum(p['cue'] for p in pairs),names=read(root/'names.json')['count'],
                panels=[dict(Counter(v['rating'] for v in r.values())) for r in reviews],
                held=len(holds&set(cases)),reopen_previous=len(affected),carried=len(earlier_provisional)-len(affected))
    lock(root/'preliminary-reopen.json',sorted(affected),issue)
    return holds&set(cases),result

if __name__=='__main__':
    os.umask(0o077)
    d,first,h4,s5=map(Path,sys.argv[1:])
    v=authored(d,True)
    evidence_readers(d,v,True)
    rows,pairs,codes=identities(d,v,first,h4,s5,True)
    print('proposed',len(v),'questions',sum(len(c['claims']) for c in v.values()),'pairs',len(pairs))
