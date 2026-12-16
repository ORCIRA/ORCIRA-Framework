"""Consistency and negative tests on a local rebuild."""
from score import *
from tempfile import TemporaryDirectory
from collections import Counter

def check_trial(out):
    def table(name):return list(csv.DictReader((out/(name+'.csv')).open()))
    def ok(path):
        return subprocess.run(['node',str(here/'audit.mjs'),'--check',str(path)],capture_output=True).returncode==0
    ss=read(out/'summary.json')
    checks=table('checks');roster=read(out/'human/facilitator.json')
    assert Counter(r['token'] for r in checks).most_common()[-1][1]==9 and len(set(r['token'] for r in checks))==18
    assert all(r['actionMatch']=='True' for r in checks)
    assert all(v['reads']==6 and v['probes']==18 for v in ss['matrix'])
    assert len(table('routes'))==205 and all(x['valid']=='True' for x in table('routes'))
    assert sum(r['explicit']==3 for r in ss['sourceMetrics'])==14
    assert all(ss['totals'][key]==value for key,value in dict(ready=17,probes=162,verified=162,fidelity=150,explicitAnchor=147).items())
    assert len(table('finding-review'))==335 and len(table('unmarked-controls'))==6
    assert len(table('shift-summaries'))==54
    assert len(read(out/'control-results.json'))==24
    assert len({s['label'] for s in roster.values()})==12
    counts=Counter()
    for slot,s in roster.items():
        assert len(set([s['author']]+[r['caseId'] for r in s['reads']]))==4
        assert sorted(r['source'] for r in s['reads'])==sorted(ROLES)
        html=(out/'human'/s['files'][1]).read_text()
        data=json.loads(re.search(r'id="bundle">(.*?)</script>',html,re.S)[1])
        assert data['label']==s['label']
        for t,r in zip(data['tasks'],s['reads'],strict=True):
            assert t['token']==r['token'] and t['caseId']==r['caseId']
            assert set(t)=={'token','caseId','record','questions','exhibits','prompts'}
            counts[(t['caseId'],r['source'],slot[0])]+=1
    assert len(counts)==36 and set(counts.values())=={1}
    files=list((out/'records').glob('*.json'))
    assert len(files)==17 and all(ok(p) for p in files)
    with TemporaryDirectory() as d:
        p=Path(d)/'bad.json'
        for k in ['change','version','unsealed','link']:
            data=read(files[0])
            if k=='change': data['findings'][0]['claim']+=' Changed.'
            if k=='version':data['version']='wrong'
            if k=='unsealed':del data['reviewDigest']
            if k=='link':data['findings'][0]['via']=[]
            write(p,data)
            assert not ok(p)
    assert not evidence_match(dict(a='yes',refs=['E1']),dict(a='yes',sets=[['E1','E2']]),{'E1','E2'})
    assert not evidence_match(dict(a='unknown',refs=['E1','E9']),dict(a='unknown',sets=[['E1']]),{'E1'})
    print('Assignments, measures, all reviewed exports, negative tests and human session balance passed.')
if __name__=='__main__':check_trial(Path(sys.argv[1]))
