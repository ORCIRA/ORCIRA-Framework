"""Preserve the original frozen join. Sort only the serialized cross-provider pair list."""
from registry import Path,pin,write,json,require,sys,os

def stable(data,report):
    require(pin(data)==report['commitment'],'input drift')
    rows=sorted(data['links'],key=lambda x:(x['eu'],x['other']))
    require(len(rows)==len({(v['eu'],v['other']) for v in rows})==report['counts']['pairs_same_day'],'duplicate match')
    copy=dict(data,links=rows)
    return copy,dict(report,commitment=pin(copy))

def run(*args):
    out=args[-1]
    copies=[]
    for d in args[:-1]:
        copies.append(stable(*(json.loads((d/f).read_bytes()) for f in ('private-links.json','corroboration.json'))))
    require(copies and all(x==copies[0] for x in copies),'different pair or cluster membership')
    out.mkdir(mode=0o700)
    data,summary=copies[0]
    write(out/'private-links.json',data)
    write(out/'corroboration.json',summary)
    print('identical membership',len(copies),'runs',summary['commitment'])

if __name__=='__main__':
    os.umask(0o077)
    run(*map(Path,sys.argv[1:]))
