"""Append verified assignments to the immutable 100-event ledger before exposure."""
from pathlib import Path
import sys,os,json,copy
from assemble import assemble,ALL
from workshop import prepare,ARMS as labels,pin,load,save,C,HERE,digest,need
# The historical workshop has a different module of the same name.
previous=sys.modules.pop('cohort')
sys.path.insert(0,str(C))
try:
    from progressive import extend,commit,CONDITIONS,ARMS
finally:
    sys.path.pop(0)
    sys.modules['cohort']=previous
prior_pin='b94eb4da6728037ce2326a832713c2ca057d0c4fa0a8fb1fb7c0327c7fdc23ce'
prior_snapshot='69575b93528bf610d1034dac83058b5eb3a179d3c30fda281169397c961768b1'
def register(root):
    old=root.parent/'core-reliability'
    before=load(old/'completed.json')
    assert commit(before)==prior_snapshot and commit(before['plan'])==prior_pin
    packets,keys=assemble(root)
    rows,frozen=prepare(root,packets)
    proofs=[s for a in ALL for s in (f'Author{a}/proposals.json',f'Blind{a}/records.txt',f'Blind{a}/calls.txt')]
    proofs+=['Screen/'+p for p in ['earlier.txt','candidates.txt','screen.txt','fg.txt','fg-review.txt','hij.txt','hij-review.txt']]
    proofs+=['selection.json','independent.json','Resolve'+ALL+'/claims.txt']
    if (root/('Resolve'+ALL)/'calls.txt').exists():proofs.append('Resolve'+ALL+'/calls.txt')
    frozen['materials']={p:digest(root/p)for p in proofs}
    frozen['selection_rule']=digest(HERE/'replacements.py')
    save(root/'frozen.json',frozen)
    settings=load(old/'settings.json')
    settings.update(protocol=digest(HERE/'PROTOCOL.md'),reporting='14 findings, two correction rounds for first case of each five. Proof check before seal.',
        scoring='masked independent reconstruction and precommitted field measures, resubmission totals reported separately',
        tool_access='offline staged workshop, two plus one optional request, common citation check')
    save(root/'settings.json',settings)
    snapshot=copy.deepcopy(before)
    stage=dict(candidate=frozen['graphs']['17'],conditions={k:commit(settings[k])for k in CONDITIONS},registrations=[])
    snapshot['plan']['increments']['500']=stage
    for n,p in rows.items():
        code=p['code'];b=(n+4)//5
        lanes={v['arm']:k for k,v in frozen['assignments'].items() if n in v['codes'].values()}
        assert set(lanes)==set(labels)
        roles={k:commit(['proof',lanes[a]])for k,a in zip(ARMS,labels)}
        roles.update(author=commit(['proof_author',code[0]]),grader=commit(['proof_blind',code[0]]),reconstructor=commit(['proof_read',b]))
        judgments=[keys[code+str(j)]for j in range(1,1+len(p['claims']))]
        source=frozen['materials']['Author'+code[0]+'/proposals.json']
        evidence=dict(rights=[source,digest(HERE/'AUTHOR.md'),digest(HERE/'PROTOCOL.md')],
            event_review=[code,p['mechanism'],frozen['materials']],evidence_review=[p['sources'],judgments],
            blind_review=[roles,frozen,judgments],key_review=[p['claims'],judgments,frozen['materials']])
        item=dict(type='constructed',stage=500,previously_seen=False,resolved_identity=True,
            event=commit([p['org'].lower(),p['day'],p['mechanism'].lower()]),organization=[commit(['operator',p['org'].lower()])],
            provider=[commit(['private synthetic SOC records',code[0],source])],family=[commit(['private synthetic SOC exercises',source])],
            template=[commit(['mechanism',p['mechanism'].lower()])],alert=commit(p['alert'].lower()),
            exhibit_set=commit(p['sources']),key=commit(p['claims']),timing=commit([p['day'],p['interval'],p['updates']]),
            assignment=commit([n,roles,frozen['assignments']]),graph=frozen['graphs']['17'],baseline_graph=frozen['graphs']['11'],
            participants=roles,attestations={k:dict(accepted=True,record=commit(v))for k,v in evidence.items()})
        snapshot['ledger']['applications'].append(item)
        stage['registrations'].append(commit(item))
    stamp=commit(snapshot['plan'])
    result=extend(before,prior_pin,snapshot,stamp)
    assert result['counts']['admitted']==125 and result['counts']['attempted']==100
    save(root/'registered.json',snapshot)
    return rows,stamp
if __name__=='__main__':
    os.umask(0o077)
    root=Path(sys.argv[1]);rows,stamp=register(root)
    save(HERE/'registration.sha256',(stamp+'\n').encode())
    print(stamp,len(rows))
