"""Carry the fixed 500-stage experiment forward, with one local desk directory per 25 cases."""
from intake import loc,stage,assemble,digest,BASE,M
from workshop import *
import grade
from enroll import commit,extend,CONDITIONS,ARMS as roles
from collections import Counter,defaultdict

def prior(root):
    dest,old=loc(root);end=stage(root)
    reference=(M if end==150 else BASE/str(end-25))/'data/enrollment.json'
    receipt=load(reference)
    snapshot=load(old/'completed.json')
    assert commit(snapshot)==receipt['submission'] and commit(snapshot['plan'])==receipt['receipt']
    assert len(snapshot['ledger']['applications'])==len(snapshot['ledger']['attempts'])==end-25
    return snapshot,receipt['receipt']
def register(root):
    dest,old=loc(root);end=stage(root)
    before,previous=prior(root)
    snapshot=copy.deepcopy(before)
    letters=(dest/'authors.txt').read_text().strip()
    packets,keys=assemble(root,letters)
    rows,frozen=prepare(root,packets)
    prior_frozen=load(old/'frozen.json')
    settings=load(old/'settings.json')
    group=snapshot['plan']['increments']['500']
    assert group['conditions']=={k:commit(settings[k])for k in CONDITIONS}
    assert all(frozen[k]==prior_frozen[k] for k in ('files','graphs','prior','task'))
    assert frozen['graphs']['17']==group['candidate']
    assert len({o['code'] for o in packets})==25
    frozen['previous']=previous
    frozen['batch_files']={p.name:digest(p)for p in [BASE/'series.py',BASE/'intake.py',dest/'PLAN.md',dest/'authors.txt']}
    proof_paths=['Screen/history.txt','Screen/current.txt','Screen/decisions.txt','selection.json','independent.json']
    proof_paths+=[s for a in letters for s in (f'Author{a}/proposals.json',f'Blind{a}/records.txt',f'Blind{a}/calls.txt')]
    proof_paths+=['Resolve'+letters+'/claims.txt']
    if (root/('Resolve'+letters)/'calls.txt').exists():proof_paths+=['Resolve'+letters+'/calls.txt']
    for a in letters:
        for name in ('AUTHOR.md','check.py'):assert digest(root/f'Author{a}'/name)==digest(M/name)
    frozen['materials']={p:digest(root/p)for p in proof_paths}
    save(root/'settings.json',settings)
    save(root/'frozen.json',frozen)
    for n,p in rows.items():
        code=p['code'];b=(n+4)//5
        lanes={v['arm']:k for k,v in frozen['assignments'].items() if n in v['codes'].values()}
        assert set(lanes)==set(ARMS)
        who={k:commit(['investigator',end,lanes[a]])for k,a in zip(roles,ARMS)}
        who.update(author=commit(['writer',end,code[0]]),grader=commit(['key_reader',end,code[0]]),
                   reconstructor=commit(['reconstructor',end,b]))
        judgments=[keys[code+str(j)]for j in range(1,1+len(p['claims']))]
        src=frozen['materials']['Author'+code[0]+'/proposals.json']
        proof=dict(rights=[src,digest(M/'AUTHOR.md'),digest(dest/'PLAN.md')],
            event_review=[code,p['mechanism'],frozen['materials']],evidence_review=[p['sources'],judgments],
            blind_review=[who,frozen,judgments],key_review=[p['claims'],judgments,frozen['materials']])
        item=dict(type='constructed',stage=500,previously_seen=False,resolved_identity=True,
            event=commit([p['org'].lower(),p['day'],p['mechanism'].lower()]),organization=[commit(['operator',p['org'].lower()])],
            provider=[commit(['private synthetic SOC records',code[0],src])],family=[commit(['private synthetic SOC exercises',src])],
            template=[commit(['mechanism',p['mechanism'].lower()])],alert=commit(p['alert'].lower()),
            exhibit_set=commit(p['sources']),key=commit(p['claims']),timing=commit([p['day'],p['interval'],p['updates']]),
            assignment=commit([n,who,frozen['assignments']]),graph=frozen['graphs']['17'],baseline_graph=frozen['graphs']['11'],
            participants=who,attestations={k:dict(accepted=True,record=commit(v))for k,v in proof.items()})
        snapshot['ledger']['applications'].append(item)
        group['registrations'].append(commit(item))
    stamp=commit(snapshot['plan'])
    result=extend(before,previous,snapshot,stamp)
    assert result['counts']['admitted']==end and result['counts']['attempted']==end-25
    save(root/'registered.json',snapshot)
    return rows,stamp

def previous_sets(root):
    """Use each graded event once, never include earlier graphs in draft.17 outcomes."""
    raw={};count=0
    for last in range(125,stage(root)+1,25):
        folder,path=(M,root.parent/'core-evidence') if last==125 else (BASE/str(last),root.parent/('core-'+str(last)))
        record=load(path/'scored.json')
        if last!=stage(root):
            assert pin(record)==load(folder/'data/scores.json')['receipt']
            assert commit(load(path/'completed.json'))==load(folder/'data/enrollment.json')['submission']
        assert set(record['cases'])==set(map(str,range(376,401)))
        for n,v in sorted(record['cases'].items()):
            count+=1
            for a in ARMS:
                v[a]['counts']=Counter(v[a]['counts'])
            raw[count]=v
    return raw

def aggregate(cases):
    arms=grade.summary(cases)
    by_group={b:{a:v['counts']for a,v in grade.summary({n:item for n,item in cases.items()if (n+4)//5==b}).items()}
              for b in sorted({(n+4)//5 for n in cases})}
    contrasts={'17-'+a:{k:evaluate.sample(cases,'17',a,k,d)for k,d in
      [('second','opening_due'),('correct','due'),('supported','due'),('complete_supported','cases'),('complete_reconstruction','cases')]}for a in ('11','N')}
    return dict(arms=arms,groups=by_group,contrasts=contrasts,cases=len(cases))

def finish(root,rows,stamp):
    dest,old=loc(root);end=stage(root)
    cases,private=grade.panel(root,rows,BLOCKS)
    need(len(cases)==25 and len(private['receipts'])==30,'incomplete review')
    result=dict(cases=cases,review=private)
    save(root/'scored.json',result)
    reports={}
    for b in BLOCKS:
        _,runs=review.project(root,rows,b)
        reports.update(runs)
    save(root/'reports.json',reports)
    scores=dict(**aggregate(cases),holds=len(private['holds']),receipt=pin(result))
    save(dest/'data/scores.json',scores)
    save(dest/'data/per-case.json',[{a:s[a]['counts']for a in ARMS}for n,s in sorted(cases.items())])
    def num(n):return n+end-400
    save(dest/'data/exceptions.json',dict(holds=[num(n)for n in private['holds']],
        exceptions=[[num(n),a,i,k,j]for n,a,i,k,j in private['exceptions']],
        changed_reviews=[[num(n),a,i,k]for n,a,i,k,*_ in private['changed_review']]))
    before=load(root/'registered.json');after=copy.deepcopy(before)
    for n,row in enumerate(before['ledger']['applications'][-25:],376):
        arms=reports[n]
        need(set(arms)==set(ARMS) and all(len(plans)==3 and len(states)==1+len(rows[n]['updates'])and all(states)
             for plans,states in arms.values()),'incomplete registration')
        after['ledger']['attempts'].append(dict(registration=commit(row),arms={
            k:dict(status='reported',receipt=commit(arms[a])) for k,a in zip(roles,ARMS)}))
    totals=extend(before,stamp,after,stamp)
    assert totals['arm_receipts']==5*end and totals['counts']['all_reports_returned']==end
    save(root/'completed.json',after)
    save(dest/'data/enrollment.json',dict(receipt=stamp,registration=commit(before),submission=commit(after),outcomes=totals,
        aggregate=commit(reports),independently_reviewed=25,qualified_graphs=0))
    pooled=previous_sets(root)
    assert len(pooled)==end-100
    save(dest/'data/pooled.json',aggregate(pooled))
    print('prior and current',end,'eligible for public stage counts')
    print('review flags',len(private['holds']),len(private['counterclaims']),len(private['changed_review']))

def status(root,rows):
    progress(root,rows);started=defaultdict(set);complete=defaultdict(set);checks=0
    for lane,info in f.allocation(rows).items():
        desk=Desk(info,rows);f.rebuild(root/'logs'/lane,desk);checks+=len(desk.queries)
        for code,n in info['codes'].items():
            if desk.stages:started[n].add(desk.arm)
            if len(desk.stages)==5 or (len(desk.stages)>=3 and code!=desk.changed):complete[n].add(desk.arm)
    print('started',len(started),'all five started',sum(len(s)==5 for s in started.values()),
          'all five finished',sum(len(s)==5 for s in complete.values()),'warnings',checks)

if __name__=='__main__':
    os.umask(0o077);op=sys.argv[1];root=Path(sys.argv[2])
    dest,old=loc(root)
    rows,stamp=register(root)
    receipt=dest/'registration.sha256'
    if op=='register':save(receipt,(stamp+'\n').encode());print(stamp)
    assert receipt.read_text().strip()==stamp
    if op=='serve':
        f.base.print=lambda *a,**kw:print('Ready',flush=True)
        f.base.serve(root,rows)
    elif op=='status':status(root,rows)
    elif op=='finish':finish(root,rows,stamp)
