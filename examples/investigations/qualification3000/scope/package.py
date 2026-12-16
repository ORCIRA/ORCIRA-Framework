"""Export only named methods and aggregate summaries. Exclude private submissions."""
import tempfile,os
from zipfile import ZipFile,ZIP_DEFLATED
from batch import *
from counts import public
from diagnostics import check
from intake import audit_input

SCRIPTS='alert align baseline batch carry challenge counts custody diagnostics dossiers free graph_check integrity package packet_adapter panels6 prepare recount replay review6 schema scope_check scope_stage test_scope trial_summary verify'.split()
DOCS='ALERT ALIGN CHALLENGE EVIDENCE FREE MEASURES README REGISTER RESULTS SCOPE'.split()
PINS='export baseline batch calculation challenge diagnostics dossiers registration review scope'.split()
COMMON='check.py comparison.py intake.py judge.py reader.py adjudication.py lineage.py lineage_reader.py CHECKER.md LINEAGE.md READER.md ADJUDICATOR.md'.split()
HISTORICAL='assignments.py projections.py consensus.py curator.py identity.py corroboration.py registry.py HOLDOUT.md SCREEN.md SECOND.md MISSING.md'.split()
ADDITIONAL='qualification3000/SOURCE-PLAN.md v12/trial/OVERLAP.md qualification11/GOAL.md qualification11/SOURCES.md qualification3000/PROTOCOL.md qualification3000/guide_frame.py qualification3000/shortlist.py v11/shared/core.definition.json v12/shared/core.definition.json qualification3000/elicitation/REGISTER.md qualification3000/elicitation/data/intake.json qualification3000/elicitation/data/carry.json'.split()

def forbidden(root,first,prior,last):
    words=set()
    def include(t):
        if isinstance(t,str) and len(t.strip())>6: words.add(t.strip().casefold())
    for proposals in [audit_input(first),*[read(p/'proposals.json') for p in (prior,last,root)]]:
        for p in proposals.values():
            for key in ['org','mechanism','alert']: include(p[key])
            for v in [*p['sources'].values(),*p['updates'],*p['claims']]: include(v['text'])
    for register in [read(last/'plan-lock.json'),read(root/'plans-PQ.json'),read(root/'plans-W.json')]:
        for panel in register.values():
            for qs in panel.values():
                for q in qs:include(q)
    for folder in [root,last,prior,first]:
        for suffix in ['review','decisions','match','rulings','ratings','skipped','opening']:
            for file in folder.glob('*/'+suffix+'.txt'):
                for row in file.read_text().splitlines():
                    if '|' in row and len(row.split('|')[-1].strip())>24:include(row.split('|')[-1])
    return words

def files():
    parent=BASE.parents[1]
    sources=[BASE/(k+('.mjs' if k=='recount' else '.py')) for k in SCRIPTS]+[BASE/(k+'.md') for k in DOCS]
    sources+=[BASE/'themes.txt',*[BASE/(k+'.sha256') for k in PINS]]
    sources+=[BASE/'data'/(k+'.json') for k in ['counts','estimates','summary','recount','diagnostics','structure','ledger','carry']]
    sources+=[EN/v for v in COMMON]+[RES/v for v in HISTORICAL]+[parent/v for v in ADDITIONAL]
    require(len(sources)==len(set(sources)) and all(f.is_file() and not f.is_symlink() for f in sources),'allowlist')
    return sources

def scan(sources,words):
    keys={w[:7] for w in words}
    for f in sources:
        raw=f.read_text().casefold()
        common=keys.intersection(raw[i:i+7] for i in range(len(raw)-6))
        if common:require(not any(w in raw for w in words if w[:7] in common),'private text in '+f.name)
        require('/'+'users/' not in raw,'local address in '+f.name)

def package(root,first,prior,last,out,zpath):
    pins()
    public(BASE/'data')
    check(BASE/'data')
    parent=BASE.parents[1]
    words=forbidden(root,first,prior,last)
    sources=files()
    require(not list(out.iterdir()) and not zpath.exists(),'destination must be empty')
    scan(sources,words)
    for src in sources:
        dest=out/'methods'/src.relative_to(parent)
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(src,dest)
    report=(BASE/'RESULTS.md').read_text().replace('](','](methods/qualification3000/scope/')
    (out/'REPORT.md').write_text(report)
    scan([out/'REPORT.md'],words)
    outputs=sorted(f for f in out.rglob('*') if f.is_file())
    require(len(outputs)==len(sources)+1,'unexpected output')
    manifest=out/'MANIFEST.sha256'
    manifest.write_text(''.join(digest(f)+'  '+str(f.relative_to(out))+'\n' for f in outputs))
    with ZipFile(zpath,'x',ZIP_DEFLATED) as archive:
        for f in [*outputs,manifest]: archive.write(f,f.relative_to(out))
    with ZipFile(zpath) as archive,tempfile.TemporaryDirectory() as tmp:
        require(archive.testzip() is None,'CRC')
        archive.extractall(tmp)
        for f in [*outputs,manifest]:
            require(digest(f)==digest(Path(tmp)/f.relative_to(out)),'archive mismatch')
    print('verified',len(outputs),'files',len(words),'private strings',digest(zpath))

if __name__=='__main__': package(*map(Path,sys.argv[1:]))
