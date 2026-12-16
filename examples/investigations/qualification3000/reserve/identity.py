"""Check the fictional organizations against all available release spellings."""
from registry import *
from corroboration import load_tables

def collect(src,index,first):
    a=prior(index,src/'veris.tar.gz',first)
    names=set(a[0])
    require(digest(src/'archive.tar.gz')==SHA,'edition drift')
    with tarfile.open(src/'archive.tar.gz','r|gz') as records:
        for m in records:
            path=m.name.split('/')
            if len(path)<3 or path[1] not in ['records','organizations'] or not m.isfile() or not m.name.endswith('.json'):
                continue
            item=json.load(records.extractfile(m))
            if path[1]=='records':
                raw=[item['victim'].get('name'),*[v.get('name') for v in item.get('parties',[])]]
            else:
                raw=[item.get('name'),item.get('legalName'),*item.get('aliases',[]),*[v.get('name') for v in item.get('names',[])]]
            names.update(map(normalize,raw))
    _,receiver=load_tables(src)
    names.update(normalize(v['name']) for v in receiver)
    names.discard('')
    return names

def run(root,index,first):
    names=collect(root/'sources',index,first)
    proposed=json.loads((root/'proposals.json').read_bytes())
    matched={k for k,p in proposed.items() if not normalize(p['org']) or normalize(p['org']) in names}
    summary=dict(names=len(names),checked=len(proposed),collisions=len(matched),screen=pin(sorted(names)))
    for name,x in [('identity.json',summary),('name-holds.json',sorted(matched))]:
        if (root/name).exists():
            require(json.loads((root/name).read_bytes())==x,'identity drift')
        else: write(root/name,x)
    print(summary)

if __name__=='__main__':
    os.umask(0o077)
    run(*map(Path,sys.argv[1:]))
