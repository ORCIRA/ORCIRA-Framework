"""Audit local commitments. Ordering comes from the live intake, never reconstructed clock times."""
from batch import *

def take(root,roles):
    result={}
    for role in roles:
        d=root/role
        head=d/'opening.txt'
        opening=d/'locked'
        require(opening.read_text()==digest(head),'changed opening')
        result[role]=digest(head)
    return result

def phase(root,key,issue,previous=None):
    letters={'readers':'YZ','adjudicators':'JK'}[key]
    roles=sorted(d.name for letter in letters for d in root.glob(letter+'[1-5]') if d.is_dir() and (d/'locked').is_file())
    target=root/('opening-'+key+'.json')
    if previous:
        earlier=read(root/('opening-'+previous+'.json'))
        require(earlier==take(root,earlier.keys()),'early opening drift')
    if key=='readers' and not previous: target=root/'opening-earlier.json'
    if not issue:roles=list(read(target))
    data=take(root,roles)
    if key=='adjudicators' or previous:
        expected={v+str(i+1) for v in letters for i in range(5 if previous else 3)}
        require(set(data)==expected,'role incomplete')
    lock(target,data,issue)
    print('opening commitments',len(data),commit(data))

if __name__=='__main__':
    os.umask(0o077)
    phase(Path(sys.argv[3]),sys.argv[2],sys.argv[1]=='seal',*sys.argv[4:])
