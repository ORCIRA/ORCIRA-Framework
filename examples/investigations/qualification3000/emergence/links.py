"""Reconcile all earlier cohorts, preserving alerts and keys as separate records."""
from panels7 import *

def prior(first,h4,s5,s6):
    first_seal=read(first/'stage-100.canonical.json')
    require(commit(first_seal)==registry.FIRST and len(first_seal['packets'])==100,'first selection')
    prior=prior_selection(h4,s5)
    carry=read(BASE/'data/carry.json')
    earlier_cases={k:v for k,v in prior.items() if k not in read(s6/'reopen.json')}
    earlier_cases.update({'06-'+k:v for k,v in read(s6/'provisional.json').items()})
    require(len(earlier_cases)==51 and commit(sorted(commit(p) for p in earlier_cases.values()))==carry['reserve_commitment'],'reserve changed')
    require(commit(sorted(commit(p) for p in first_seal['packets'].values()))==carry['first_commitment'],'stage changed')
    return first_seal['packets'],earlier_cases

def archive(first,h4,s5,s6):
    legacy,refs,old,codes=earlier(first,h4,s5)
    new=read(s6/'proposals.json')
    require(commit(new)==read(s6/'identity-input.json')['incoming'] and len(new)==100,'history')
    old.update({f'L{i:03}':v for i,v in enumerate(new.values(),393)})
    codes.update({f'L{i:03}':'06-'+k for i,k in enumerate(new,393)})
    stage,carry=prior(first,h4,s5,s6)
    ids={v['org']:k for k,v in old.items() if k not in codes}
    stage_alias={ids[p['org']]:p for p in stage.values()}
    require(len(stage_alias)==100 and len(old)+len(legacy)==492,'legacy size')
    return legacy,refs,old,codes,stage_alias,carry

def frame7(cases,first,h4,s5,s6):
    legacy,refs,old,codes,stage,carry=archive(first,h4,s5,s6)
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
def identities7(root,cases,first,h4,s5,s6,issue):
    rows,refs,codes,pairs=frame7(cases,first,h4,s5,s6)
    lock(root/'identity-input.json',dict(legacy=refs,incoming=commit(cases),rows=commit(rows),pairs=commit(pairs),prior_codes=codes),issue)
    for role in ['I1','I2']:
        # Replace the number-only phrase cue by plain phrases, preserving full pair data.
        ranking=[dict(p,phrases=p['plain']) for p in pairs]
        files={f:(EN/f).read_text() for f in ['LINEAGE.md','CHECKER.md','lineage_reader.py','check.py']}
        files['CHECKER.md']=files['CHECKER.md'].replace('120 new',str(len(cases))+' new').replace('an earlier development inventory','492 prior research examples')+"""
Check every R alert against the whole frame and each other, including actual evidence using the supplied reader. Do not assume cues are exhaustive. Use only offline material. A comparison cue here uses shared four-word phrases free of numeric placeholders. Hold any R case whose primary mechanism is an earlier first-stage theme of account activity and identity attribution, outages and recovery, software release artifacts, endpoint use versus presence, transaction consistency, privacy from accidental visibility, physical custody or telemetry reliability. Incidental overlap alone is fine. Prior examples L308 to L492 may share a broad topic because they belong to this same final reserve but must not be the same event, disguised retelling, causal template or organization. No attack instructions or technical investigation. You are assessing reuse only.
"""
        files['frame.txt']=lin.packet(rows,ranking,role)
        send(root/role,files,issue)
        lock(root/role/'evidence.json',rows,issue)
    return rows,pairs,codes

from paired import ratings

def prior_warnings(first,h4,s5,s6,stage):
    result={}
    for wave,d in enumerate((h4,s5,s6),4):
        p=read(d/'proposals.json')
        retained=read(d/'provisional.json')
        rows=read(d/'I1/evidence.json')
        for lane in ['I1','I2']:
            x=validate(d/lane/'decisions.txt',rows)
            for k,rating in x.items():
                for tag in set(rating['related'])&stage.keys():
                    require(k not in retained,'preexisting cross-stage alias')
                    result[(wave,k,tag)]=(p[k],stage[tag])
        for k,packet in p.items():
            for tag,account in stage.items():
                if automatic(packet,account):
                    require(k not in retained,'preexisting match to stage')
                    result[(wave,k,tag)]=(packet,account)
    return result

def automatic(x,y):
    a,b=lin.features(text_packet(x)),lin.features(text_packet(y))
    return (bool(a['records']&b['records']) or a['alert']==b['alert'] or lin.shape(x)==lin.shape(y) or
            any(registry.normalize(x[t])==registry.normalize(y[t]) for t in ('mechanism','org')))

def link_review(root,cases,args,issue):
    rows,pairs,codes=identities7(root,cases,*args,False)
    panels=[validate(root/lane/'decisions.txt',rows) for lane in ['I1','I2']]
    lock(root/'lineage.json',panels,issue)
    held=set(read(root/'names.json')['held'])
    stage,carry=archive(*args)[4:]
    cross=prior_warnings(*args,stage)
    old=len(cross)
    def hold(i,j):
        held.update((i,j))
        if j in stage: cross[(7,i,j)]=(cases[i],stage[j])
    for p in pairs:
        if p['hold']:hold(p['left'],p['right'])
    for v in panels:
        for k,x in v.items():
            if x['rating']!='clear':held.add(k)
            for related in x['related']:hold(k,related)
    reopened={codes[k] for k in held if k in codes and codes[k] in carry}
    flags=held&cases.keys()
    totals=dict(names=read(root/'names.json')['count'],prior=492,comparisons=len(pairs),
      within=len(cases)*(len(cases)-1)//2,cues=sum(x['cue'] for x in pairs),automated=sum(x['hold'] for x in pairs),
      panels=[dict(Counter(t['rating'] for t in panel.values())) for panel in panels],held=len(flags),
      prior_reopened=len(reopened),prior_warnings=old,additional_warnings=len(cross)-old)
    lock(root/'overlap.json',dict(held=sorted(flags),reopened=sorted(reopened),warnings=[list(v) for v in sorted(cross)],stats=totals),issue)
    return flags,reopened,cross,totals

def pair_material(root,alerts,issue):
    pairs=sorted(alerts,key=lambda p:commit(['06-warning',p]))
    views=[]
    for label in ['X1','X2']:
        body=[]
        d=root/label
        for i in sorted(range(len(pairs)),key=lambda j:commit([label,j])):
            tag='B'+str(i+1).zfill(3)
            body.append('## Pair '+tag)
            for p in sorted(alerts[pairs[i]],key=lambda x:commit([label,tag,x['org']])):
                v=text_packet(p)
                body.extend(['Account '+v['summary'],*v['records'],''])
        send(d,{'pairs.txt':'\n'.join(body)+'\n',**{n:(STUDY/n).read_text() for n in ['CHECKPAIR.md','paired.py']}},issue)
        if not issue:views.append(ratings(d))
    if issue:return
    require(views[0].keys()==views[1].keys(),'unequal pair assignments')
    stats=Counter(total=len(pairs))
    clear=set()
    for i,p in enumerate(pairs,1):
        key=f'B{i:03}'
        codes=[v[key]['rating'] for v in views]
        ok=codes==['distinct','distinct']
        stats['joint_distinct']+=int(ok)
        stats['agreement']+=int(codes[0]==codes[1])
        stats['prior_distinct' if p[0]<7 else 'new_distinct']+=int(ok)
        if ok:clear.add(p)
    stats['quarantined_pairs']=len(pairs)-len(clear)
    stats['affected_first']=len({p[-1] for p in pairs if p not in clear})
    return views,stats
