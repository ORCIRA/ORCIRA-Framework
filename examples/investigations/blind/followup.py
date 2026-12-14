"""Authored counterchecks for two alternative paths. Never score as reader output."""
from reader_adapter import load, here, replay, save


def verify_alternatives(dest, latest):
    trial = here/'trial'
    packets = {p['id']:p for p in load(trial/'confirmation.json')}
    iris = {c['id']:c for c in load(trial/'iris.json')}
    jade = {c['id']:c for c in load(trial/'jade.json')}
    c = jade['C']
    assert c['claims'][4]['step']==0
    assert [s['q'] for s in c['steps'][1:5]] == ['received']*4
    # Preserve the communication entry and four individual receipts.
    inventory, sufficiency = iris['C']['steps'][5:7]
    inventory['from']=5
    final = c['steps'].pop()
    final.update(why='Visits 1–7 retain each receipt and the separate roster result. T4 is still open.',
                 also=list(range(1,8)), **{'from':7})
    c['steps'].extend([inventory,sufficiency,final])
    c['claims'][4].update(step=7,gap='')

    # Preserve the rejected request, the other copy and the new object.
    # A separate question about identity retains the missing caller evidence.
    l = iris['L']
    l['steps'][:2] = jade['L']['steps'][:2]
    for n, obj, start, end in [(4,'R','19:10','19:40'),(5,'R','19:00','19:25'),(7,'P','19:00','20:00')]:
        visit = l['steps'][n-1]
        assert visit['q']=='reconciled'
        visit.update(q='history',window=['2026-06-22T'+t+':00Z' for t in (start,end)],
                     bindings=dict(subject='Deletion of '+obj,entityId='Archive A7 copy '+obj,
                                   stateKind='object presence',transitionKind='successful deletion',
                                   historySource='inventories and scoped operation logs'),
                     **{'from':2})
    assert l['steps'][5]['q']=='reconciled' and l['steps'][5]['answer']=='unknown'
    for case in (c,l):
        for i,claim in enumerate(case['claims']):
            assert claim['step'] and not claim.get('gap')
            assert claim['answer']==case['steps'][claim['step']-1]['answer']
            assert claim['answer']==iris[case['id']]['claims'][i]['answer']
    report = replay(dest/'authored',latest,packets,{'author':[c,l]})
    assert all(s['routing']==s['handoff']=='pass' for s in report['strict'].values())
    save(dest/'authored'/'examples.json',[c,l])
