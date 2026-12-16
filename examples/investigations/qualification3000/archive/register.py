"""Register and revalidate the new increment with the existing progressive gate."""
from pathlib import Path
import sys,json,os
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from progressive import commit,extend,validate,ARMS,CONDITIONS
from prepare import read,write,digest
old_pin='8f7882ec781b3dc43cb053c26f1db3928d8aca630483d7985412771aa65357ea'
def save(path,x):write(path,json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')))
def register(root):
    prior=read(root.parent/'core-joins/excluded-ledger.json')
    snapshot=read(root.parent/'core-joins/excluded-ledger.json')
    ledger=snapshot['ledger'];plan=snapshot['plan']
    pin=read(root/'frozen.json')
    packets=read(root/'packets.json');key=read(root/'independent.json');origins=read(root/'origins.json')
    assert [pin[x] for x in ('packets','key_review','origins')]==list(map(commit,(packets,key,origins)))
    screen=[digest((root/'Screening'/s).read_bytes()) for s in ['choices.txt','earlier.txt','selected.txt','notes.txt']]
    rights=read(root/'llm-citation.json')['data']['attributes']
    assert rights['doi']=='10.5281/zenodo.14018219' and rights['rightsList'][0]['rightsIdentifier']=='cc-by-4.0'
    names=dict(zip(ARMS,('N','11','G11','15','G15')))
    for n,p in enumerate(packets,251):
        c=p['code'];o=origins[c];b=(n+4)//5
        lanes={v['arm']:k for k,v in pin['assignments'].items() if n in v['codes'].values()}
        assert set(lanes)==set(names.values())
        roles={k:commit(['hist',lanes[a]]) for k,a in names.items()}
        roles.update(author=commit(['hist_key',c[0]]),grader=commit(['hist_check',c[0]]),reconstructor=commit(['hist_read',b]))
        judgments=[key[c+str(j)] for j in range(1,1+len(p['claims']))]
        reviews=dict(rights=[rights['doi'],rights['rightsList']],event_review=[screen,o],
            evidence_review=[o['blob'],p['sources'],judgments],blind_review=[roles,pin['rules'],judgments],
            key_review=[p['claims'],judgments])
        row=dict(type='observed',stage=100,previously_seen=False,resolved_identity=True,
            event=commit(['status',o['origin'],o['event']]),organization=[commit(['operator',o['origin']])],
            provider=[commit(['archive',rights['doi']]),commit(['status provider',o['origin']])],
            family=[commit(['incident timeline',rights['doi']])],template=[commit(['mechanism',o['pattern'].lower()])],
            alert=commit(p['alert'].lower()),exhibit_set=commit(p['sources']),
            key=commit(p['claims']),timing=commit([p['day'],p['interval'],p['updates'],o['revised']]),
            assignment=commit([n,roles,pin['assignments']]),graph=pin['graphs']['15'],baseline_graph=pin['graphs']['11'],
            participants=roles,attestations={k:dict(accepted=True,record=commit(v)) for k,v in reviews.items()})
        ledger['applications'].append(row)
    settings=dict(protocol=pin['rules']['archive/PROTOCOL.md'],model='same Codex inherited model in fresh contexts',
        reasoning='xhigh',tool_access='offline local desk and supplied Core index only',time_limit='no additional deadline',
        work_limit='5 cases, two plans of at most 10, 2+1 records, up to 10 new questions, 14 findings maximum per case',
        scoring='independent blinded export reconstruction then locked evidence key and field score v1',
        reporting='first report then two simulated replacements on one of five',randomization='sha256 ordered cases, groups and anonymous aliases v1')
    assert set(settings)==set(CONDITIONS)
    plan['increments']['100']=dict(registrations=list(map(commit,ledger['applications'])),candidate=pin['graphs']['15'],
        conditions={k:commit(v) for k,v in settings.items()})
    stamp=commit(plan)
    totals=extend(prior,old_pin,snapshot,stamp)
    assert totals['counts']['admitted']==25
    save(root/'settings.json',settings)
    save(root/'registered.json',snapshot)
    return stamp,snapshot
if __name__=='__main__':
    os.umask(0o077)
    stamp,_=register(Path(sys.argv[1]))
    if len(sys.argv)==3 and stamp!=sys.argv[2]:raise ValueError('registration drift')
    print(stamp)
