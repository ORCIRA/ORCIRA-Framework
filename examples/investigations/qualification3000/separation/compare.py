from labels import *
from tempfile import TemporaryDirectory
import shutil


def calculate(root,args,issue):
    first,active,_=inventory(args)
    frozen=read(args[0]/'stage-100.canonical.json')['register']
    families={r['key']:r['family'] for r in frozen}
    require(len(families)==len(frozen)==len(first)==100,'unique registered key commitments')
    require(all(families[commit(p['claims'])]==commit(['sim-stage1-topic',p['code'][0]]) for i,p in first.items()),'family assignments')
    require(Counter(p['code'][0] for p in first.values())==dict(zip('ABCDEFGH',(12,13,10,14,13,12,12,14))),'labels')
    prior=read(root/'boundary.json')
    original,_,adjudication=referrals(root,args)
    original.update(collect(root,adjudication,False,'adjudicated'))
    m=supplemental(root,args)
    second=collect(root,m,issue,'sensitivity')
    require((root/'boundary.json').stat().st_mtime_ns<(root/'wording.json').stat().st_mtime_ns,'order')
    for label in m:
        require((root/'wording.json').stat().st_mtime_ns<(root/label/'decisions.txt').stat().st_mtime_ns
                <(root/'sensitivity.json').stat().st_mtime_ns,'wording order')
    panels={**original,**second}
    def group(k,condition):
        g='UV' if condition=='final' and k in original['U'] else 'RS' if condition=='names' else 'LM'
        return [panels[label][k] for label in g]
    def known(k,condition):
        return all(row==[first[k]['code'][0],'certain'] for row in group(k,condition))
    def protected(k,condition):
        return all(conf=='certain' and code!='X' for code,conf in group(k,condition))
    def outside(k,condition):
        return all(clear(row) for row in group(k,condition))
    def rate(keys,field):
        return matrix(tuple('both' if field(k,c) else 'other' for c in ['initial','names']) for k in keys)
    def stats(keys):
        return {c:dict(exact=sum(known(k,c) for k in keys),recognized=sum(protected(k,c) for k in keys),
                       outside=sum(outside(k,c) for k in keys)) for c in ('initial','names','final')}
    def agreed(keys):
        return matrix(tuple(r[0] for r in group(k,'names')) for k in keys)
    current=set(prior['survivors'])
    require(current=={k for k in active if outside(k,'final')},'adjudication drift')
    unflagged={k for k in current if outside(k,'names')}
    pending=current-unflagged
    register=dict(pending=sorted(pending),standing=sorted(unflagged),watch=prior['opening_review'],
       previous=commit(prior),excluded=prior['excluded'],reopen=prior['reopen'],initial=prior['initial'],
       survivors=prior['survivors'])
    require(not (set(register['reopen'])&current) and len(current)==86,'prior exclusion reversed')
    save(root/'screened.json',json.dumps(register,sort_keys=True).encode(),issue)
    stats_by_id=[]
    for label in 'ABCDEFGH':
        keys=[k for k,v in first.items() if v['code'][0]==label]
        stats_by_id.append(dict(code=label,n=len(keys),**stats(keys)))
    return dict(opening=stats(first),codes=agreed(first),by_family=stats_by_id,
        joint=rate(first,known),membership=rate(first,protected),
        reserve=rate(active,outside),reserve_agreement=agreed(active),provisional=len(current),
        final_vs_names=matrix(tuple('both' if outside(k,c) else 'other' for c in ['final','names']) for k in active),
        flagged=len(pending),both_clear=len(unflagged),
        both_protected=sum(protected(k,'names') for k in pending),register_digest=commit(register),
        exposure=exposure([active[k] for k in unflagged]) if unflagged else None,
        summary=contrasts(stats_by_id),attempts=0)


def contrasts(rows):
    def delta(keys):
        n=sum(k['n'] for k in keys)
        return sum(k['names']['exact']-k['initial']['exact'] for k in keys)/n
    return dict(difference=delta(rows),omitting=[delta([r for r in rows if r!=item]) for item in rows])


def contents(root):
    return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file() and p.name!='PRIVATE.sha256'}


def manifest(root,issue):
    paths=contents(root)
    save(root/'PRIVATE.sha256',''.join(v+'  '+k+'\n' for k,v in sorted(paths.items())).encode(),issue)
    return paths


def replay(root,args):
    known=manifest(root,False)
    with TemporaryDirectory() as t:
        dest=Path(t)/'copy'
        def responses(mapping):
            for lane in mapping:
                shutil.copyfile(root/lane/'decisions.txt',dest/lane/'decisions.txt')
        responses(assignments(dest,args,True))
        responses(referrals(dest,args,True)[2])
        require(json.loads(json.dumps(compute(dest,args,True)))==read(HERE/'data/review.json'),'primary drift')
        responses(supplemental(dest,args,True))
        require(json.loads(json.dumps(calculate(dest,args,True)))==read(HERE/'data/sensitivity.json'),'supplement drift')
        require(known==contents(dest)==manifest(root,False),'replay mismatch')
    print('Recreated',len(known),'files from the original submissions and masked sources.')


if __name__=='__main__':
    os.umask(0o077)
    root,*args=map(Path,sys.argv[2:])
    require(sys.argv[1] in ('verify','seal'),'action')
    sealing=sys.argv[1]=='seal'
    require(json.loads(json.dumps(compute(root,args,False)))==read(HERE/'data/review.json'),'primary drift')
    result=calculate(root,args,sealing)
    save(HERE/'data/sensitivity.json',(json.dumps(result,indent=2,sort_keys=True)+'\n').encode(),sealing)
    if sealing:manifest(root,True)
    replay(root,args)
