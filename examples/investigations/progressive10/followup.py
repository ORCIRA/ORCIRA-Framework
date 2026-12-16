"""Exploratory checks added after collection. Never presented to these investigators."""
from engine import E, Q, short, check


def route_card(source, answer, target):
    edge = E[source,answer,target]
    meta = edge['metadata']
    keep = meta.get('retainBindings', [])
    independent = short(meta.get('requiresIndependentMatch',''))
    same = meta['scopeRule']=='same-event'
    requirements = (['Keep the same event, subject and interval.'] if same else
                    ['Identify the record and fields connecting the two observations.'])
    if independent:
        requirements.append('First confirm an independent match at '+independent+' for this event.')
    if keep:
        requirements.append('Carry over the same '+', '.join(keep)+'.')
    requirements.append('Establish the new answer from evidence.')
    return dict(source=source,answer=answer,target=target,guard=edge['guardOutcome'],
                question=Q[target]['prompt'],lead=meta['leadBasis'],scope=meta['scopeRule'],
                retained=keep,independent=independent,activation=meta['activation'],
                requirements=' '.join(requirements))


def compare_bindings(card, origin, proposed):
    """Check only the named retained values. Matching cannot establish an evidentiary link."""
    missing, changed = [], []
    for key in card['retained']:
        if not all(isinstance(side.get(key),str) and side[key].strip() for side in (origin,proposed)):
            missing.append(key)
        elif origin[key]!=proposed[key]:
            changed.append(key)
    return dict(missing=missing,changed=changed)


def impact(steps, seeds):
    """Follow evidence dependencies from withdrawn findings, excluding pure navigation."""
    affected = set(seeds)
    check(affected <= {s['id'] for s in steps}, 'No such seed')
    for s in steps:
        if affected.intersection(s['uses']):
            affected.add(s['id'])
    return affected


def challenge(runs):
    # Simulate withdrawal of the first changed claim only, on the original checkpoint.
    # The key defines the seed. It does not pick downstream visits for the propagation.
    rows = []
    for run in runs:
        before = [s for s in run['steps'] if s['stage']=='before']
        claims = run['before']
        predictions = {i for i,v in enumerate(claims,1) if v['changed']}
        seed = min(predictions)
        roots = claims[seed-1]['via']
        affected = impact(before, roots)
        impacted = {i for i,v in enumerate(claims,1) if affected.intersection(v['via'])}
        # Navigation alone can miss an answer or touch a verdict unaffected by the correction.
        navigation = impact([dict(s,uses=[s['parent']] if s['parent'] else []) for s in before], roots)
        via_navigation = {i for i,v in enumerate(claims,1) if navigation.intersection(v['via'])}
        rows.append(dict(case=run['case'],arm=run['arm'],lane=run['lane'],seed_claim=seed,seed_visits=roots,
                         affected_visits=sorted(affected),expected_other=sorted(predictions-{seed}),
                         evidence_alerts=sorted(impacted-{seed}),navigation_alerts=sorted(via_navigation-{seed}),
                         evidence_exact=(impacted==predictions),navigation_exact=(via_navigation==predictions)))
    return rows
