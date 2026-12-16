"""Recompute each public table against protected inputs and recorded submissions."""
from score import *
from patterns import patterns
from effort import effort
from work import work
from summary import public

def check_batch(root,seal,prev,early,lo,hi):
    name=f'{lo*5-4:03}-{hi*5:03}'
    data=HERE/'data'
    blocks=range(lo,hi+1)
    result,cases,pins=report(root,seal,prev,early,blocks)
    need(encode(dict(rows=cases,receipts=pins))==(root/'scores'/(name+'.json')).read_bytes(),'private receipt drift')
    need(encode(result)==(data/(name+'.json')).read_bytes(),'score drift')
    rows=records(seal)
    for label,fn in [('effort',effort),('patterns',patterns),('work',work)]:
        need(encode(fn(root,rows,blocks))==(data/(label+'-'+name+'.json')).read_bytes(),label+' drift')
    need(public(lo*5-4,hi*5)==(HERE/('cases-'+name+'.md')).read_text(),'table drift')
    return result
if __name__=='__main__':
    os.umask(0o077)
    root,seal,prev,early=map(Path,sys.argv[1:5])
    low,high=map(int,sys.argv[5:])
    study=load(root/'study.json')
    need(study['graphs']==DIGEST and study['roster']==SEAL and study['config']==pin(allocation(records(seal))),'registration')
    for name,sig in study['files'].items():
        need(digest((HERE/name).read_bytes())==sig,'procedure changed')
    print('Replayed',check_batch(root,seal,prev,early,low,high)['cases'],'investigations in all five groups')
