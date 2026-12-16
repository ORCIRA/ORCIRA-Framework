"""Recount which pairs of best-fit labels account for unresolved referrals."""
from labels import *

if __name__=='__main__':
    mode=sys.argv[1]
    require(mode in ('seal','verify'),'mode')
    root,*args=map(Path,sys.argv[2:])
    reg=read(root/'screened.json')
    require(commit(reg)==read(HERE/'data/sensitivity.json')['register_digest'],'changed final register')
    v=collect(root,supplemental(root,args),False,'sensitivity')
    codes=Counter('/'.join(sorted(v[x][k][0] for x in 'RS')) for k in reg['pending'])
    require(sum(codes.values())==67,'pending cases')
    save(HERE/'data/topics.json',(json.dumps(dict(both_integrity=codes['E/E'],both_privacy=codes['F/F'],
        other=67-codes['E/E']-codes['F/F']),indent=2)+'\n').encode(),mode=='seal')
    print('Verified cause of classification referrals at the code level.')
