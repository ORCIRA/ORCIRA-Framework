"""Re-run the locked screens with only the receiver missing-value encoding corrected."""
import corroboration as c
import sensitivity as s
from reconcile import stable
from leverage import impact
from registry import *
from contextlib import contextmanager

@contextmanager
def valid_receivers():
    # Inject the same one-field input transformation at both original verified loaders.
    load=c.load_tables
    require(s.load_tables is load,'inconsistent raw inputs')
    def clean(src):
        rows,receivers=load(src)
        for r in receivers:
            if normalize(r['name'])=='not available':
                r['name']=''
        return rows,receivers
    c.load_tables=s.load_tables=clean
    try: yield
    finally: c.load_tables=s.load_tables=load

def correct(root,index,first,out):
    src,primary=root/'sources',root/'screen1'
    for f in ('screen','secondary','sensitivity','missing','linkage'):
        for row in (HERE/(f+'.sha256')).read_text().splitlines():
            h,name=row.split('  ')
            require(digest(HERE/name)==h,'method drift')
    out.mkdir(mode=0o700)
    previous=prior(index,src/'veris.tar.gz',first)
    _,raw=c.load_tables(src)
    placeholder={r['incident_id'] for r in raw if normalize(r['name'])=='not available'}
    cases={i for v in json.loads((root/'eu1/private-links.json').read_bytes())['secondary'] for i in [v['reference'],*v['related']]}
    primary_matches=set()
    with tarfile.open(src/'archive.tar.gz','r|gz') as records:
        for m in records:
            path=m.name.split('/')
            if len(path)<3 or path[1] not in ['records','organizations'] or not m.isfile() or not m.name.endswith('.json'): continue
            item=json.load(records.extractfile(m))
            if path[1]=='records':
                values=[item['victim'].get('name'),*[v.get('name') for v in item.get('parties',[])]]
            else:
                values=[item.get('name'),item.get('legalName'),*item.get('aliases',[]),*[v.get('name') for v in item.get('names',[])]]
            if 'not available' in set(map(normalize,values)): primary_matches.add(m.name)
    with valid_receivers():
        _,filtered=c.load_tables(src)
        names={r['incident_id'] for r in filtered if normalize(r['name'])}
        report,private=c.evaluate(src,previous,primary)
        fixed,r=stable(private,report)
        members={k for item in fixed['secondary'] for k in [item['reference'],*item['related']]}
        require(not members-names,'unknown receiver retained')
        write(out/'private-links.json',fixed)
        write(out/'corroboration.json',r)
        s.run(src,index,src/'veris.tar.gz',first,primary,out,out/'stress')
    opaque=json.loads((out/'stress/opaque-inputs.json').read_bytes())
    write(out/'impact.json',{k:impact(v) for k,v in opaque.items()})
    changes=dict(placeholder_rows=sum(normalize(r['name'])=='not available' for r in raw),
        affected_ids=len(placeholder),old_frame_affected=len(cases&placeholder),
        other_name_present=len(cases&placeholder&names),old_frame_dropped=len(cases-members),
        added=len(members-cases),retained=len(cases&members),primary_label_occurrences=len(primary_matches))
    write(out/'correction.json',changes)
    print(changes,r['counts'])
    require(not primary_matches,'primary overlap check required')

if __name__=='__main__':
    os.umask(0o077)
    correct(*map(Path,sys.argv[1:]))
