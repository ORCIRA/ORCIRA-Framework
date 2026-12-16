"""Reserve independently reviewed candidates in frozen order without trial enrollment.
Never add applications or attempts. Raw inputs and reference resolutions remain private.
"""
from collections import Counter,defaultdict
import json,sys,os
from pathlib import Path
from copy import deepcopy
from intake import HERE,commit,rank,read,store,author_packets,digest,need,audit_input,projection
from comparison import compare_all,resolve
from adjudication import apply
from relationships import combine,groups
from phrases import audit as phrase_stats
from lineage import normalize,frame

def choose(packets,clusters,held,capacity=100,limit=13):
    """Hold linked sets against earlier exposures. Use only one eligible member per resolved cluster."""
    ordered=sorted(packets,key=lambda k:rank(packets[k]))
    position={k:i for i,k in enumerate(ordered)}
    pool=set()
    reason={}
    all_ids=[k for c in clusters for k in c['members']]
    need(sorted(all_ids)==sorted(packets),'incomplete partition')
    for c in clusters:
        represented=False
        for k in sorted(c['members'],key=position.get):
            if k in held:
                reason[k]='reference hold'
            elif c['reason'] in ('earlier','unresolved'):
                reason[k]='development overlap' if c['reason']=='earlier' else 'unresolved lineage'
            elif represented:
                reason[k]='related proposal'
            else:
                pool.add(k)
                represented=True
    selected=[]
    counts=Counter()
    for cap in (limit,capacity):
        for k in ordered:
            if k not in pool or k in selected or len(selected)>=capacity:
                continue
            bucket=packets[k]['code'][0]
            if counts[bucket]<cap:
                selected.append(k)
                counts[bucket]+=1
    for k in sorted(pool):
        reason[k]='reserved' if k in selected else 'unused within stage'
    return selected,reason

def show_stats(group):
    summary=Counter()
    for p in group:
        summary.update(dict(packets=1,records=len(p['sources']),updates=2,
            objectives=len(p['claims']),opportunities=3*len(p['claims'])))
        n_changed=n_check=n_unknown=0
        for q in p['claims']:
            summary['discoverable']+=int(q['opening']=='a')
            for i,r in enumerate(q['key']):
                summary['answers_'+r['answer']]+=1
                n_unknown+=int(r['answer']=='u')
                summary['requires_join']+=int(all(len(s)>1 for s in r['sources']))
                if i:
                    prev=q['key'][i-1]
                    change=p['updates'][i-1]
                    if prev['answer']!=r['answer']:
                        n_changed+=1
                    elif all(change['withdraws'] in s for s in prev['sources']) and all(change['id'] in s for s in r['sources']):
                        n_check+=1
        summary.update(dict(with_unknown=int(bool(n_unknown)),changes=n_changed,retained_recheck=n_check))
        need(n_changed>0 and n_check>0,'selected record fails changes')
    return dict(summary)

def release(sealed):
    cases,stats,hold=apply(sealed)
    proposals=audit_input(sealed)
    links=combine(sealed)
    clusters=groups(cases,links)
    pairs=read(sealed/'pairs.json')
    # Exact matches remain quarantined if independently overlooked.
    exact=set()
    for pair in pairs:
        if pair['hold']:
            exact.update({pair['left'],pair['right']} & set(cases))
    need(not exact,'exact reuse requires new review')
    selected,reasons=choose(cases,clusters,hold)
    need(len(selected)==len(set(selected))<=100,'invalid stage size')
    cohorts={k:commit(['group',c['members']]) for c in clusters for k in c['members']}
    groups_seen=set()
    register=[]
    manifest=[]
    for k in selected:
        p=cases[k]
        need(cohorts[k] not in groups_seen,'related event selected twice')
        groups_seen.add(cohorts[k])
        original=proposals[k]
        public=projection(p,k)
        need(public==projection(original,k),'adjudication altered the exhibits or objective')
        scope=[p['org'],p['day'],p['interval']]
        records=[{'id':s,'sha256':commit(x)} for s,x in p['sources'].items()]
        updates=[{'id':e['id'],'withdraws':e['withdraws'],'sha256':commit(e)} for e in p['updates']]
        aliases={'organization':commit(['org',normalize(p['org'])]),
            'event':commit(['event',scope,normalize(p['mechanism'])]),
            'family':commit(['sim-stage1-topic',p['code'][0]]),
            'provider':commit(['provider','ORCIRA original simulation wave 01']),
            'template':cohorts[k],'mechanism':commit(['mechanism',normalize(p['mechanism'])])}
        entry=dict(aliases,position=k,alert=commit([scope,p['alert']]),revisions=updates,records=records,
                   exhibit_set=commit([records,updates]),key=commit(p['claims']),original=commit(original),packet=commit(public),
                   stage=100,origin='constructed',status='reserved pending enrollment',
                   provenance='Original fictional records commissioned for local offline evaluation only',
                   rights_review='Original use only. No external publication or redistribution authorized by this review.',
                   independent_model_family=False)
        register.append(entry)
        manifest.append(commit(entry))
    for field in ('organization','event','mechanism','template','exhibit_set','packet'):
        need(len(register)==len({entry[field] for entry in register}),'duplicate reservation '+field)
    need(len(manifest)==len(set(manifest)),'duplicate registration commitment')
    private=dict(hold=hold,components=clusters,resolution=reasons,register=register,
        packets={k:cases[k] for k in selected},ordering=[commit(cases[k]) for k in selected])
    result=dict(phase='reference preparation only',origin='constructed',
        rulings=stats,held_key=len(hold),key_hold_reasons=dict(Counter(v for items in hold.values() for v in items)),
        relationship_decisions=dict(Counter(r for a,b,r in links)),
        groups=dict(Counter(x['reason'] for x in clusters)),dispositions=dict(Counter(reasons.values())),
        selected=show_stats([cases[k] for k in selected]),groups_selected=dict(sorted(Counter(cases[k]['code'][0] for k in selected).items())),
        reservations=manifest,register_commitment=commit(register),eligible_shortfall=max(0,100-len(selected)),
        registered=0,attempted=0,qualified=0,holdout_committed=False)
    return private,result

def freeze(sealed,out):
    for pin in HERE.glob('*.sha256'):
        for line in pin.read_text().splitlines():
            h,f=line.split('  ')
            need(digest(HERE/f)==h,'registration changed '+f)
    original=read(HERE.parent/'data/ledger.json')
    need(not original['applications'] and not original['attempts'],'update progress from the real ledger')
    private,public=release(sealed)
    stats,cues=phrase_stats(sealed)
    need(stats==read(sealed/'phrase-sensitivity.json'),'cue change')
    store(sealed/'stage-100.json',private)
    store(out/'selection.json',public)
    store(out/'phrase-sensitivity.json',stats)
    print({k:v for k,v in public.items() if k!='reservations'})

if __name__=='__main__':
    os.umask(0o077)
    freeze(*map(Path,sys.argv[1:]))
