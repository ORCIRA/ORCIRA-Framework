"""All early decisions predate evidence. The later roles never see the predictions."""
from commission12 import *
from early import *
from history9 import lin,registry,validate,text_packet
from itertools import combinations,product
import lineage11 as last
# Previous study used a special frozen override for two late edits. Never apply it here.
import frozen,prepare
batch.collect=prepare.collect=frozen.collect_final
batch.STUDY=HOME

def history(*args):
    legacy,refs,old,codes,stage,carry=last.history(*args[:-1])
    root=args[-1]
    prior=read(C11/'data/carry.json')
    incoming=read(root/'proposals.json')
    require(commit(incoming)==read(root/'identity-input.json')['incoming'] and len(incoming)==100,'prior proposals')
    for n,(k,v) in enumerate(incoming.items(),793):
        alias=f'L{n:03}'
        require(alias not in old,'alias reuse')
        old[alias]=v
        codes[alias]='11-'+k
    added=read(root/'provisional.json');dropped=read(root/'reopen.json')
    sig=read(C11/'data/summary.json')['status']['commitments']
    require(commit(added)==sig['provisional'] and commit(dropped)==sig['reopen'],'prior decisions')
    require(len(dropped)==1 and set(dropped)<=carry.keys(),'missing prior')
    carry={k:v for k,v in carry.items() if k not in dropped}
    carry.update({'11-'+k:v for k,v in added.items()})
    for group,tag,size in [(stage,'first',100),(carry,'reserve',92)]:
        require(len(group)==size and commit(sorted(commit(v) for v in group.values()))==prior[tag+'_commitment'],'historical selection')
    require(len(legacy)+len(old)==892,'history')
    return legacy,refs,old,codes,stage,carry

def short(root,args,inject):
    a=batch.alerts(root)
    legacy,refs,old,codes,stage,carry=history(*args)
    rows={k:dict(summary=v['summary'],records=[]) for k,v in legacy.items()}
    rows.update({k:dict(summary=text_packet(v)['summary'],records=[]) for k,v in old.items()})
    for k,row in a.items():
        p=row.split('|')
        rows[k]=dict(summary=' / '.join([p[2],p[3],p[6]]),records=[])
    features={k:lin.features(r) for k,r in rows.items()}
    pairs=[]
    for stream in (combinations(sorted(a),2),product(sorted(a),sorted(legacy.keys()|old.keys()))):
        for i,j in stream:
            x,y=features[i],features[j]
            pairs.append(dict(left=i,right=j,same_record=False,phrases=sum('#' not in g for g in x['grams']&y['grams']),
                words=round(len(x['words']&y['words'])/max(1,len(x['words']|y['words'])),5)))
    require(len(pairs)==94150,'comparison set')
    lock(root/'early-index.json',dict(rows=commit(rows),pairs=commit(pairs),past=commit(refs)),inject)
    for role in ['F1','F2']:
        send(root/role,{'SHORT.md':(HOME/'SHORT.md').read_text(),'frame.txt':lin.packet(rows,pairs,role),
             **{k:(batch.EN/k).read_text() for k in ['check.py','lineage_reader.py']}},inject)
        lock(root/role/'evidence.json',rows,inject)
    return rows

def opening12(root,args,index):
    author(root,False)
    previous=names(args[:-1],index)
    require(len(previous)==66285 and commit(sorted(previous))==read(args[-1]/'names.json')['history'],'name inventory')
    previous.update(normalize(v['org']) for v in read(args[-1]/'proposals.json').values())
    a=batch.plan_materials(root,True)
    choices={k:normalize(v.split('|')[2]) for k,v in a.items()}
    freq=Counter(choices.values())
    rejected=sorted(k for k,v in choices.items() if not v or v in previous or freq[v]!=1)
    lock(root/'names.json',dict(history=commit(sorted(previous)),count=len(previous),checked=len(a),held=rejected),True)
    short(root,args,True)
    print('alerts',len(a),'past names',len(previous),'name holds',len(rejected))

def sealed(root,args,issue):
    rows=short(root,args,False)
    data=[validate(root/lane/'decisions.txt',rows) for lane in ('F1','F2')]
    lock(root/'early-decisions.json',data,issue)
    print('early panels',list(map(len,data)))
    return data

def freeze12(root,args):
    sealed(root,args,True)
    release(root)

if __name__=='__main__':
    os.umask(0o077)
    mode=sys.argv[1];root,*args=map(Path,sys.argv[2:])
    if mode=='open':opening12(root,args[:-1],args[-1])
    elif mode=='release':freeze12(root,args)
    else:issue(root,mode)
