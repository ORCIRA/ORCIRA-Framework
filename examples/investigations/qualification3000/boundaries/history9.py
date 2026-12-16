"""Closed research archive. Prior cases retain all existing flags and identifiers."""
from bootstrap import *

def history(first,h4,s5,s6,s7,s8):
    legacy,refs,old,codes,stage,carry=archive(first,h4,s5,s6)
    proposals=read(s7/'proposals.json')
    require(commit(proposals)==read(s7/'identity-input.json')['incoming'] and len(proposals)==100,'prior proposals')
    previous=read(PREVIOUS/'data/carry.json')
    start=1+len(old)+len(legacy)
    require(start==493,'prior archive changed')
    for n,(k,v) in enumerate(proposals.items(),start):
        tag=f'L{n:03}'
        old[tag]=v
        codes[tag]='07-'+k
    drops=read(s7/'reopen.json')
    require(len(set(drops))==len(drops)==7 and set(drops)<=carry.keys(),'reopened')
    carry={k:v for k,v in carry.items() if k not in drops}
    carry.update({'07-'+k:v for k,v in read(s7/'provisional.json').items()})
    require(len(carry)==81 and commit(sorted(commit(v) for v in carry.values()))==previous['reserve_commitment'],'changed prior selection')
    require(commit(sorted(commit(v) for v in stage.values()))==previous['first_commitment'],'changed first')
    recent=read(s8/'proposals.json')
    require(commit(recent)==read(s8/'identity-input.json')['incoming'] and len(recent)==100,'previous identity changed')
    earlier=read(STUDY.parent/'discovery/data/carry.json')
    for n,(k,v) in enumerate(recent.items(),593):
        tag=f'L{n:03}'
        old[tag]=v
        codes[tag]='08-'+k
    revoked=read(s8/'reopen.json')
    require(len(set(revoked))==len(revoked)==10 and set(revoked)<=carry.keys(),'prior reopened')
    carry={k:v for k,v in carry.items() if k not in revoked}
    carry.update({'08-'+k:v for k,v in read(s8/'provisional.json').items()})
    require(len(carry)==82 and commit(sorted(commit(v) for v in carry.values()))==earlier['reserve_commitment'],'changed carry')
    require(commit(sorted(commit(v) for v in stage.values()))==earlier['first_commitment'],'changed first set')
    require(len(old)+len(legacy)==692,'past episodes')
    return legacy,refs,old,codes,stage,carry
def frame8(cases,first,h4,s5,s6,s7,s8):
    legacy,refs,old,codes,stage,carry=history(first,h4,s5,s6,s7,s8)
    complete={**old,**cases}
    rows={**legacy,**{k:text_packet(v) for k,v in complete.items()}}
    features={k:lin.features(v) for k,v in rows.items()}
    shapes={k:{lin.shape(v)} for k,v in complete.items()}
    for k,v in stage.items():shapes[k].add(lin.shape(v))
    for k,name in codes.items():
        if name in carry:shapes[k].add(lin.shape(carry[name]))
    pairs=[]
    iterator=[combinations(sorted(cases),2),product(sorted(cases),sorted(legacy.keys()|old.keys()))]
    for group in iterator:
        for i,j in group:
            row=lin.similarity(features[i],features[j])
            def same(field):
                return j in complete and registry.normalize(cases[i][field])==registry.normalize(complete[j][field])
            grams=features[i]['grams']&features[j]['grams']
            row.update(left=i,right=j,same_org=same('org'),same_cause=same('mechanism'),
                       same_shape=bool(shapes[i]&shapes.get(j,set())),plain=sum('#' not in t for t in grams))
            row['hold']=any(v for k,v in row.items() if k.startswith('same_'))
            row['cue']=row['hold'] or row['plain']>0 or row['words']>=.24
            pairs.append(row)
    return rows,refs,codes,pairs
def identities8(root,cases,first,h4,s5,s6,s7,s8,issue):
    rows,refs,codes,pairs=frame8(cases,first,h4,s5,s6,s7,s8)
    lock(root/'identity-input.json',dict(legacy=refs,incoming=commit(cases),rows=commit(rows),pairs=commit(pairs),prior_codes=codes),issue)
    for role in ['I1','I2']:
        # Replace the number-only phrase cue by plain phrases, preserving full pair data.
        ranking=[dict(p,phrases=p['plain']) for p in pairs]
        files={f:(EN/f).read_text() for f in ['LINEAGE.md','CHECKER.md','lineage_reader.py','check.py']}
        files['CHECKER.md']=files['CHECKER.md'].replace('120 new',str(len(cases))+' new').replace('an earlier development inventory','692 prior research examples')+"""
Check every R alert against the whole frame and each other, including actual evidence using the supplied reader. Do not assume cues are exhaustive. Use only offline material. A comparison cue here uses shared four-word phrases free of numeric placeholders. Hold any R case whose primary mechanism is an earlier first-stage theme of account activity and identity attribution, outages and recovery, software release artifacts, endpoint use versus presence, transaction consistency, privacy from accidental visibility, physical custody or telemetry reliability. Incidental overlap alone is fine. Prior examples L308 to L692 may share a broad topic because they belong to this same final reserve but must not be the same event, disguised retelling, causal template or organization. No attack instructions or technical investigation. You are assessing reuse only.
"""
        files['frame.txt']=lin.packet(rows,ranking,role)
        send(root/role,files,issue)
        lock(root/role/'evidence.json',rows,issue)
    return rows,pairs,codes

from paired import ratings

def compare_events(root,cases,args,issue):
    rows,pairs,codes=identities8(root,cases,*args,False)
    reviews=[validate(root/lane/'decisions.txt',rows) for lane in ['I1','I2']]
    lock(root/'lineage.json',reviews,issue)
    held=set(read(root/'names.json')['held'])
    stage,carry=history(*args)[4:]
    cross={}
    def hold(i,j):
        held.update((i,j))
        if j in stage:cross[(9,i,j)]=(cases[i],stage[j])
    for v in pairs:
        if v['hold']:hold(v['left'],v['right'])
    for panel in reviews:
        for k,x in panel.items():
            if x['rating']!='clear':held.add(k)
            for j in x['related']:hold(k,j)
    reopened={codes[k] for k in held if k in codes and codes[k] in carry}
    flags=held&cases.keys()
    stats=dict(names=read(root/'names.json')['count'],prior=692,comparisons=len(pairs),within=len(cases)*(len(cases)-1)//2,
        cues=sum(x['cue'] for x in pairs),automated=sum(x['hold'] for x in pairs),
        panels=[dict(Counter(t['rating'] for t in panel.values())) for panel in reviews],
        held=len(flags),prior_reopened=len(reopened),warnings=len(cross))
    lock(root/'overlap.json',dict(held=sorted(flags),reopened=sorted(reopened),warnings=[list(x) for x in sorted(cross)],stats=stats),issue)
    return flags,reopened,cross,stats

def collision(cases,resolved,args):
    legacy,refs,old,codes,stage,carry=history(*args)
    bins=defaultdict(set)
    for k,v in old.items():bins[lin.shape(v)].add(codes.get(k,k))
    for src in (stage,carry,cases,resolved):
        for k,v in src.items():bins[lin.shape(v)].add(k)
    rejected=set()
    for b in bins.values():
        if len(b)>1 and set(resolved)&b:rejected.update(b)
    return rejected&cases.keys(),rejected&carry.keys(),rejected&stage.keys()
