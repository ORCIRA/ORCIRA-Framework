"""Keep the original intake rules, use a new theme list and name ledger."""
from start import *
import route,launch,stage9,decision9,history9,additions
from registry import normalize
from collections import Counter

# Each invocation is a new process. Reuse the pinned release's permutations.
# Scope readers and adjudicators are freshly assigned across rounds.
batch.STUDY=HERE

def names(args,index):
    first,h4,*other=args
    prior=launch.identity.collect(h4/'sources',index,first)
    require(commit(sorted(prior))==read(h4/'identity.json')['screen'],'screen drift')
    for d in (h4,*other):
        if d==other[-1]:
            require(len(prior)==66185 and commit(sorted(prior))==read(d/'names.json')['history'],'last screen')
        prior.update(normalize(v['org']) for v in read(d/'proposals.json').values())
    return prior

def opening(root,args,index):
    start(root,False)
    previous=names(args,index)
    a=batch.plan_materials(root,True)
    choices={k:normalize(v.split('|')[2]) for k,v in a.items()}
    freq=Counter(choices.values())
    held=sorted(k for k,v in choices.items() if not v or v in previous or freq[v]!=1)
    lock(root/'names.json',dict(history=commit(sorted(previous)),count=len(previous),checked=len(a),held=held),True)
    print('alerts',len(a),'past names',len(previous),'name holds',len(held))

def release(root):
    launch.release(root)
    for letter in LETTERS:
        batch.send(root/letter,{'RECORDS.md':(HERE/'RECORDS.md').read_text()},True)

def issue(root,mode):
    if mode=='nominate':print('events',len(batch.propose(root,True)[0]))
    elif mode=='contest':
        print('panels',launch.close(root,'WPQ',True))
        launch.contest(root,True)
        print('consolidated issues',sum(len(v['claims']) for v in read(root/'scope-base.json').values()))
    elif mode=='release':release(root)
    elif mode=='records':
        v,_=stage9.unkeyed(root,True)
        print('drafts',len(v),'original exhibits',sum(len(p['sources']) for p in v.values()),'proposed additions',sum(len(p['add']) for p in v.values()))
    elif mode=='keys':
        items,records,extra=stage9.keyed(root,True)
        print('review',dict(Counter(x['status'] for x in extra.values())),'additional issues',sum(len(x['extra']) for x in extra.values()),'total',sum(len(x['items']) for x in items.values()))
    else:raise ValueError('unknown stage')

if __name__=='__main__':
    os.umask(0o077)
    mode=sys.argv[1];root,*args=map(Path,sys.argv[2:])
    if mode=='open':opening(root,args[:-1],args[-1])
    else:issue(root,mode)
