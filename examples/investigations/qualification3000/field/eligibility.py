"""Adjudicate existing development evidence, without consulting investigation performance."""
import subprocess
from roster import roster,reserve_check
from field import *
from results import check_batch

def screening(seal,prev,early):
    index=roster(seal,prev,early)
    cases=records(seal)
    registry=load(seal/'stage-100.canonical.json')['register']
    trace=load(prev/'trace.json')
    bank=load(prev/'updated.json')
    names={v['event']:k for k,v in trace.items()}
    origin={names[v['event']]:n for n,v in index.items()}
    need(len(origin)==100 and len(set(t['mechanism'] for t in registry))==100,'registration identifiers')
    reserve_check(registry,[])
    components=Counter(v['component'] for v in trace.values() if v['component'])
    links=load(prev/'links.json')
    resolutions=load(early/'recheck.json')
    reuse=load(HERE.parent/'premises/data/reuse.json')
    need(bank['wave16']['controls_passed'] and reuse['controls_passed'],'reuse controls')
    need(pin(links)==bank['wave16']['pairs'] and pin(resolutions)==reuse['ledger'],'origin review')
    flagged={tuple(sorted(pair)) for pair,_ in links}
    checked={tuple(sorted(t['pair'])):t for t in resolutions if t['kind']=='flagged'}
    need(len(flagged)==8 and set(checked)==flagged,'pair identity')
    unresolved={k for pair,t in checked.items() if t['warning'] or not t['recommend_distinct'] for k in pair}
    cleared={k for pair in checked for k in pair}-unresolved
    # Each case in the latest warning list must be explained. A warning on an
    # earlier distinctness check is not silently cleared by a later review.
    earlier=load(prev/'references.json')
    proposals=load(early/'assessments.json')
    need(pin(proposals)==load(HERE.parent/'premises/data/proof.json')['ledger'],'recommendation drift')
    latest={tuple(t['key']):t for t in proposals}
    need(len(latest)==len(proposals)==124,'review coverage')
    def reference(key):
        k,phase,j=key
        return cases[origin[k]]['claims'][j]['key'][phase]
    for t in earlier:
        z=tuple(t['key'])
        need(t['expected']==reference(z),'reference changed')
        if z not in latest:
            need(t['reason']=='matched' and t['answers_match'] and t['common'] and t['selected'][0]==t['expected']['answer'],'unresolved reference')
    holds=defaultdict(set)
    proof=defaultdict(list)
    for z,t in latest.items():
        k,i,j=z
        ref=reference(z)
        need(t['proposal']['original']==pin(ref),'proposal not bound to original')
        if t['action'] in ('answer','unresolved'):
            holds[k].add(t['action'])
            continue
        need(t['action'] in ('affirm','support'),'unrecognized ruling')
        selected=t['proposal']['suggested']
        pair=[ref['answer'],selected['sources']]
        need(t['selected'] in t['agreement'] and selected['answer']==ref['answer'] and pair in t['proposal']['shared'],'no joint proof')
        need(any(v['option']==pair and v['votes']=='mm' for v in t['proofs']),'unreviewed proof')
        live=active(cases[origin[k]],i)
        need(pair[1] and set(pair[1])<=live.keys(),'retired source')
        if ref['answer']=='u':need(selected['more'] and selected['more']!='-','unknown lacks reopening')
        if t['action']=='support':proof[k].append(t['commitment'])
    decisions={}
    for k,n in origin.items():
        tr=trace[k];reg=registry[n-1];packet=cases[n]
        need(pin(reg)==tr['registered'] and reg['key']==pin(packet['claims']),'unregistered reference')
        need(reg['provenance'] and reg['rights_review'] and bank['snapshots'][tr['evidence']]['status']=='opening','source')
        source=[dict(id=s,sha256=pin(v)) for s,v in packet['sources'].items()]
        changes=[dict(id=v['id'],withdraws=v['withdraws'],sha256=pin(v)) for v in packet['updates']]
        need(reg['records']==source and reg['revisions']==changes and reg['exhibit_set']==pin([source,changes]),'evidence changed')
        for claim in packet['claims']:
            need(claim['opening'] in ('a','e') and len(claim['key'])==3,'timing')
            for i,ref in enumerate(claim['key']):
                need(ref['sources'] and all(s and set(s)<=active(packet,i).keys() for s in ref['sources']),'invalid reference evidence')
        need(all(bank['snapshots'][other]['status'] in ('excluded','reopened') for other in tr['broader']),'active historical relation')
        cause=bool(set(tr['reasons'])&{'earlier link','later link'} or tr['alerts'])
        if cause:holds[k].add('historical link')
        if components[tr['component']]>1:holds[k].add('possible common origin')
        if k in unresolved or (k in bank['watch'] and not tr['reasons'] and k not in cleared):holds[k].add('active pair')
        need(set(tr['reasons'])<={'earlier link','later link','outside','uncertain','disagree'},'other warning')
        decisions[n]=dict(event=reg['event'],prior=bool(index[n]['source_review'] or index[n]['disputed']),
                          holds=sorted(holds[k]),equivalents=sorted(proof[k]))
    return decisions,registry

def report(root,seal,prev,early):
    # Freeze the eligibility classification before joining performance.
    subprocess.run([sys.executable,"-B",HERE/"verify_keys.py",seal,prev,early],check=True)
    decisions,regs=screening(seal,prev,early)
    save(root/'eligibility-v1.json',decisions)
    check_batch(root,seal,prev,early,1,20)
    scores=load(root/'scores/001-100.json')['rows']
    totals=Counter();reasons=Counter()
    cohorts={key:{a:Counter() for a in ARMS} for key in ('eligible','held')}
    for n,item in decisions.items():
        status='held' if item['holds'] else 'eligible'
        totals[status]+=1
        reasons.update(item['holds'])
        totals[status+'_with_prior_warning']+=item['prior']
        totals[status+'_with_alternative_proof']+=bool(item['equivalents'])
        for a in ARMS:
            c=scores[str(n)][a]['counts']
            need(c['cases']==1 and c['snapshots']==1+2*c['corrected'],'missing review')
            cohorts[status][a].update(c)
    result=dict(constructs=100,provider_count=len({r['provider'] for r in regs}),source_families=len({r['family'] for r in regs}),
                decisions=pin(decisions),method=digest((HERE/'ELIGIBILITY.md').read_bytes().split(b'\n## First 100 results\n')[0]),totals=totals,holds=reasons,groups=cohorts)
    save(HERE/'data/eligibility-v1.json',result)
    print(totals,reasons)
    for a,c in cohorts['eligible'].items():
        print(a,*[c[k] for k in ['cases','opening_due','second','due','supported','complete_supported','complete_reconstruction','all_checks']])
if __name__=='__main__':
    os.umask(0o077)
    report(*map(Path,sys.argv[1:]))
