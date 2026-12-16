"""Hash the independent lists as soon as the isolated roles finish and check exposure boundaries."""
from batch import *
def close(root,group,issue):
    table={}
    counts=Counter()
    for panel in group:
        for name,ids in roster(alerts(root),panel):
            d=root/name
            batch=plans(d)
            table[name]=digest(d/'plans.txt')
            require(list(batch)==ids,'missing question list')
            counts[panel]+=sum(map(len,batch.values()))
    lock(root/('commit-'+group+'.json'),table,issue)
    return dict(counts)
if __name__=='__main__':
    os.umask(0o077)
    d=Path(sys.argv[2])
    issue=sys.argv[1]=='seal'
    if issue: before(d)
    print(close(d,'PQW',issue))
