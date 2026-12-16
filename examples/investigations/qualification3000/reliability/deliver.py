"""Count one matched attempt per historical event, append all terminal receipts only once."""
from register_next import *
def seal(root):
    pin,start=register(root)
    assert pin==(HERE/'registration.sha256').read_text().strip()
    final=read(root/'registered.json')
    reports=read(root/'reports.json')
    packets=read(root/'packets.json')
    assert set(reports)==set(map(str,range(326,351)))
    for n,entry in enumerate(start['ledger']['applications'][75:],326):
        items=reports[str(n)]
        arm_names=['N','11','G11','15','G15']
        assert sorted(items)==sorted(arm_names)
        phases=3 if packets[n-326]['updates'] else 1
        assert all(len(row[1])==phases and len(row[0])==3 and all(row[1])for row in items.values())
        final['ledger']['attempts'].append(dict(registration=commit(entry),
            arms={k:dict(status='reported',receipt=commit(items[a])) for k,a in zip(ARMS,arm_names)}))
    totals=extend(start,pin,final,pin)
    assert totals['arm_receipts']==500 and totals['counts']['all_reports_returned']==100
    save(root/'completed.json',final)
    save(HERE/'data/enrollment.json',dict(receipt=pin,prior=prior_pin,submission=commit(final),
        registration=commit(start),outcomes=totals,aggregate=commit(reports)))
    print(totals['counts']['all_reports_returned'])
if __name__=='__main__':seal(Path(sys.argv[1]))
