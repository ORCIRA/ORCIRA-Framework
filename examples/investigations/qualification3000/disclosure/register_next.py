"""Extend the same 100-event registration, leaving the original 25 results untouched."""
from pathlib import Path
import sys,json,os
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from progressive import commit,extend,ARMS,CONDITIONS
from screen import sha
def read(p):return json.loads(p.read_bytes())
def save(path,x):
    path.parent.mkdir(parents=True,exist_ok=True)
    body=json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
    if path.exists():assert body==path.read_bytes()
    else:
        with path.open('xb') as fp:fp.write(body)
prior_pin='531068166d955cbfc738a1c2c5ca52d56310cf056fb2d849ccd45d749c17db52'
def register(root):
    old=root.parent/'core-archive'
    before=read(old/'completed.json')
    assert commit(before)=='0aa6962e6e05768bd0db890ae24e0e6ddab2ac6653d6c2ab048ce36913d1447b'
    snapshot=read(old/'completed.json')
    group=snapshot['plan']['increments']['100'];settings=read(old/'settings.json')
    assert group['conditions']=={k:commit(settings[k]) for k in CONDITIONS}
    frozen=read(root/'frozen.json')
    packets=read(root/'packets.json');keys=read(root/'independent.json');origins=read(root/'origins.json')
    assert [frozen[k] for k in ('packets','key_review','origins')]==list(map(commit,(packets,keys,origins)))
    assert frozen['graphs']==read(old/'frozen.json')['graphs']
    assert read(root/'catalog.json')['licenses'][0]['name']=='US-PD'
    proof={s:sha((root/s).read_bytes())for s in ('catalog.json','disclosures.csv','Independent/choices.txt','Independent/prior.txt',
        'Independent/selected.txt','Independent/notes.txt','Attribution/check.txt','Attribution/decisions.txt','excerpts.json','alerts.json','Mapping/questions.txt')}
    assert len({o['entity'] for o in origins.values()})==25
    assert all(len({o[k] for o in origins.values()})==25 for k in ('event','pattern','name_prefix'))
    assert all(len(set(d['participants'].values()))==8 for d in snapshot['ledger']['applications'])
    names=dict(zip(ARMS,('N','11','G11','15','G15')))
    for n,p in enumerate(packets,276):
        code=p['code'];o=origins[code];b=(n+4)//5
        lanes={v['arm']:k for k,v in frozen['assignments'].items() if n in v['codes'].values()}
        assert len(lanes)==5
        roles={k:commit(['privacy',lanes[a]]) for k,a in names.items()}
        roles.update(author=commit(['priv_key',code[0]]),grader=commit(['priv_check',code[0]]),reconstructor=commit(['priv_read',b]))
        judgments=[keys[code+str(j)] for j in range(1,1+len(p['claims']))]
        records=dict(rights=[proof['catalog.json'],proof['disclosures.csv']],event_review=[proof,o],
            evidence_review=[o['event'],p['sources'],judgments],blind_review=[roles,frozen['rules'],judgments],
            key_review=[p['claims'],judgments,frozen['questions']])
        item=dict(type='observed',stage=100,previously_seen=False,resolved_identity=True,
            event=o['event'],organization=[o['entity'],o['name_prefix']],
            provider=[commit(['source','HHS OCR'])],family=[commit(['HHS OCR public reporting archive'])],
            template=[commit(['mechanism',o['pattern'].lower()])],alert=commit(p['alert'].lower()),
            exhibit_set=commit(p['sources']),key=commit(p['claims']),timing=commit([p['day'],p['interval'],p['updates'],o['revised']]),
            assignment=commit([n,roles,frozen['assignments']]),graph=frozen['graphs']['15'],baseline_graph=frozen['graphs']['11'],
            participants=roles,attestations={k:dict(accepted=True,record=commit(v)) for k,v in records.items()})
        snapshot['ledger']['applications'].append(item)
        group['registrations'].append(commit(item))
    assert len(packets)==25
    stamp=commit(snapshot['plan'])
    result=extend(before,prior_pin,snapshot,stamp)
    assert result['counts']['admitted']==50 and result['counts']['attempted']==25
    save(root/'registered.json',snapshot)
    save(root/'settings.json',settings)
    return stamp,snapshot
if __name__=='__main__':
    os.umask(0o077)
    stamp,_=register(Path(sys.argv[1]))
    if len(sys.argv)==3:assert stamp==sys.argv[2]
    print(stamp)
