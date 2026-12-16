"""Regenerate or verify the shared Core v4 investigation fixtures from the framework root."""
import json
import argparse
import sys
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256

ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
REVIEW=ROOT/'review/core-investigations'
sys.path.insert(0,str(REVIEW))
from graph import definition, encoded, verify
from cases import extend
from acceptance import evaluate
from inventory import reconcile
from collections import Counter, defaultdict
import csv

GROUPS=('mail','identity','cloud','endpoint','services')

def compile_all(folder, graph=None):
    # Independent regressions can supply a successor. The v4 build always uses its original pin.
    if graph is None:
        graph=definition()
    raw=encoded(graph)
    output=folder/'records'
    output.mkdir(parents=True,exist_ok=True)
    core=output/'core.definition.json'
    core.write_bytes(raw)
    edges={e['id'].split(':')[-1]:e for e in graph['transitions']}
    digest=sha256(raw).hexdigest()
    cases=[]
    for group in GROUPS:
        sampled=[]
        for original in json.loads((REVIEW/(group+'.json')).read_bytes()):
            case=extend(original)
            steps=case['steps']
            assert sum(s['from']==0 for s in steps)==1 and steps[0]['q'] in {f'Q{i}' for i in range(1,8)}
            for i,s in enumerate(steps):
                if not s['from']:
                    continue
                p=steps[s['from']-1]
                key=f"{p['q']}-{p['answer']}-{s['q']}"
                edge=edges[key]
                s['basis']=edge.get('metadata',{}).get('leadBasis',f"Assess {s['q']} independently after the finding at {p['q']}.")
                if s['q']=='handoff':
                    assert set(s['inputs'])==set(range(1,i+1))
                if not s.get('inputs'):
                    s['inputs']=[s['from']]
            sampled.append(case)
            cases.append(case)
        (folder/(group+'.json')).write_bytes(encoded(sampled))
    result=subprocess.run(['node',REVIEW/'exchange.mjs',ROOT,output,core,folder],check=True,stdout=subprocess.PIPE)
    exchange=json.loads(result.stdout)
    assert exchange['validated']==20 and exchange['pin']['sha256']==digest
    validation=json.loads(subprocess.check_output(['node',HERE/'verify.mjs',output]))
    assert len(validation)==20
    return graph,cases,exchange,validation


def exports(folder,graph,cases,exchange,validation):
    output=folder/'records'
    rows=[]
    scenarios=[]
    used=defaultdict(set)
    routes=defaultdict(set)
    outcomes=Counter()
    prior={}
    for c,history,review in zip(cases,exchange['results'],validation,strict=True):
        cid=c['id']
        assert cid==history['id']==review['id']
        name=cid+'.record.json'
        file=output/name
        record=json.loads(file.read_bytes())
        assert record['definitionReferences']==[exchange['pin']]
        assert record['dependencies']==[]
        assert all(history[k]=='pass' for k in ['historical','current','composition'])
        rows.extend(evaluate(c,record))
        # Store canonical compact records. validateBundle consumes the parsed record.
        file.write_bytes(encoded(record))
        answers=Counter()
        decisions=[e for e in record['entries'] if e['type']=='Decision']
        for q in c['steps']:
            used[q['q']].add(cid)
            answers[q['answer']]+=1
        outcomes.update(answers)
        for e in decisions:
            for item in e.get('selections',[]):
                routes[item['transitionId'].split(':')[-1]].add(cid)
        assert review['unknown']==answers['unknown']
        scenarios.append(dict(id=cid,title=c['title'],record=name,sha256=sha256(file.read_bytes()).hexdigest(),
            start=c['steps'][0]['q'],assessments=len(c['steps']),outcomes=answers,
            parallel=sum(len(e.get('selections',[]))>1 for e in decisions),
            joins=sum(len(s.get('inputs',[]))>1 and s['q']!='handoff' for s in c['steps']),
            gaps=len(c['gaps']),tests={**history,**review}))
        if cid=='16':
            prior=c['steps'][15]['proof']
    assert len(rows)==46 and Counter(r['previous'] for r in rows)==dict(partial=12,open=14,covered=20)
    with (folder/'coverage.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        for row in rows:
            w.writerow({**row,'steps':' '.join(map(str,row['steps'])),'outcomes':' '.join(row['outcomes'])})
    assert prior['counts']==dict(yes=1,no=0,unknown=239)
    # Counterfactual replay is separate from the 20 unchanged evidence sets.
    extra=dict(member='B16 ordinal 002',id='test receipt 2',origin='test destination',
               reference='synthetic second receipt',outcome='yes')
    late=reconcile([r['member'] for r in prior['rows']],
                   [o for r in prior['rows'] for o in r['observations']]+[extra],True)
    (folder/'late-inventory.json').write_bytes(encoded(late))
    correction=json.loads(subprocess.check_output(['node',HERE/'late-receipt.mjs',folder]))
    (folder/'late-result.json').write_bytes(encoded(correction))
    qmap=graph['metadata']['questionAliases']
    stats=dict(questions=len(graph['questions']),routes=len(graph['transitions']),
        primaryReach=verify(graph),aliasedQuestions=len(qmap),groups=len(set(qmap.values())),
        aliasedRoutes=len(graph['metadata']['transitionAliases']),
        steps=exchange['steps'],outcomes=outcomes,selections=exchange['steps']-len(cases),
        parallel=sum(x['parallel'] for x in scenarios),joins=sum(x['joins'] for x in scenarios),
        usedQuestions=len(used),usedRoutes=len(routes),sharedQuestions=sum(len(c)>1 for c in used.values()),
        sharedRoutes=sum(len(c)>1 for c in routes.values()),gapChecks=len(rows),
        previous=dict(Counter(r['previous'] for r in rows)),outcomeControls=sum(r['checks'] for r in rows))
    shared=lambda d:{k:sorted(v) for k,v in d.items() if len(v)>1}
    catalog=dict(status='investigation draft',core=exchange['pin'],stats=stats,scenarios=scenarios,
                 reused=dict(questions=shared(used),routes=shared(routes)),checks=rows,correction=correction)
    (output/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(stats))
    return output

def materialize(folder,check):
    generated=exports(folder,*compile_all(folder))
    pinned=HERE/'shared'
    if check:
        if sorted(x.name for x in generated.glob('*.json'))!=sorted(x.name for x in pinned.glob('*.json')):
            raise ValueError('Shared artifact inventory differs')
    else:
        pinned.mkdir(exist_ok=True)
    for f in generated.glob('*.json'):
        target=pinned/f.name
        if check:
            if f.read_bytes()!=target.read_bytes():
                raise ValueError('Regenerate '+target.name)
        else:
            target.write_bytes(f.read_bytes())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--out',type=Path,help='Also export authoring traces and the counterfactual records outside the checkout')
    args=parser.parse_args()
    if not __debug__ or Path.cwd()!=ROOT:
        raise SystemExit('Run with assertions enabled from the framework root')
    if args.out and (args.out.resolve().is_relative_to(ROOT) or ROOT.is_relative_to(args.out.resolve())):
        raise SystemExit('Select an output directory outside the framework checkout.')
    with TemporaryDirectory() as temporary:
        materialize(args.out.resolve() if args.out else Path(temporary),args.check)
