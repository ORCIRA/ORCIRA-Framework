"""Post-trial scope review. Narrative annotations are separate from blind reader grades."""
import json

from engine import D, E, check


def audit(steps):
    notes = json.loads((D/'lead_review.json').read_bytes())
    by_visit = {(s['lane'],s['id']):s for s in steps}
    rows = []
    for s in steps:
        if s['arm'] != 'graph' or not s['parent']:
            continue
        lane, i = s['lane'], s['id']
        parent = by_visit[lane,s['parent']]
        triple = (parent['q'],parent['a'],s['q'])
        e = E[triple]
        meta = e['metadata']
        grade, remark = notes[lane].pop(str(i))
        check(grade in ('consistent','uncertain','changed scope'), 'Scope review grade')
        rows.append(dict(case=s['case'], lane=lane, origin=s['parent'], visit=i,
                         rule_id=e['id'], guard=parent['a'], test=parent['q'], target=s['q'],
                         source=s['source'], evidence_previously_available=s['known'],
                         retained=meta.get('retainBindings',[]), scope=meta['scopeRule'],
                         guidance=meta['leadBasis'], review=grade, comment=remark))
    check(not any(notes.values()), 'Unmatched scope note')
    return rows
