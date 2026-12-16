"""Explicit interpretation of source observation IDs, not inferred from the output being tested."""
# The first five histories list a subset. Each unresolved member remains open.
# Window means original scope of collection, never a fabricated per-device time.
INVENTORIES={
    '01':(False,['positive']),
    '04':(False,['unresolved']),
    '05':(False,['positive']),
    '07':(False,['unresolved']),
    '20':(False,['unresolved']),
    'level-008':(True,['positive','unresolved']),
    'level-049':(True,['positive','explicit-negative','unresolved'])
}
COVERAGE={'08':['gap']+['unverified']*3,'09':['unverified']*4,'level-020':['verified']*4}
COMMIT={'03':'unverified','17':'committed','20':'unverified','level-006':'committed',
        'level-046':'committed','level-075':'queued','level-100':'committed'}
RECEIPT={'04':'unverified','10':'unverified','level-048':'unverified',
         **{'level-'+k:'exact-receipt' for k in ['008','015','031','065']},
         **{'level-'+k:'excluded' for k in ['053','070','093']}}
def profile(cid,s,req,refs):
    k=s['k']
    scope=dict(**s['fields'],window=s['time'])
    if k=='inventory':
        complete,statuses=INVENTORIES[cid]
        manifest=dict(complete=complete,memberIds=req['members'],exhibitIds=refs)
        rows=[dict(memberId=m,sourceId=scope['sourceId'],status=status,
                   answer={'positive':'yes','explicit-negative':'no','unresolved':'unknown'}[status],
                   collection=s['time'],exhibitIds=refs) for m,status in zip(req['members'],statuses,strict=True)]
        return dict(**scope,manifest=manifest,members=rows)
    base=dict(**scope,basis=s['statement'],exhibitIds=refs)
    if k=='coverage':
        checks=dict(zip(['collection','retention','query','time'],COVERAGE[cid],strict=True))
        return dict(**base,checks=checks,status={'08':'gap','09':'unverified','level-020':'continuous'}[cid])
    if k=='commit':return dict(**base,status=COMMIT[cid])
    if k=='stage':
        assert cid=='03' and 13<=s['source']<=17
        return dict(**base,status='unverified')
    if k=='received':
        status=RECEIPT[cid]
        if status=='excluded':return dict(**base,status=status,complete=True)
        # The receipt handle is a local reference to the original synthetic observation.
        if status=='exact-receipt':return dict(**base,status=status,receiptId=refs[0],verified=True)
        return dict(**base,status=status)
