"""Append one terminal result per condition, independently from grading."""
from register import *
PIN='531068166d955cbfc738a1c2c5ca52d56310cf056fb2d849ccd45d749c17db52'
def results(root):
    stamp,start=register(root)
    assert stamp==PIN
    final=read(root/'registered.json')
    records=read(root/'reports.json')
    packets=read(root/'packets.json')
    assert set(records)==set(map(str,range(251,276)))
    arms=['N','11','G11','15','G15']
    for n,entry in enumerate(start['ledger']['applications'],251):
        reports=records[str(n)]
        assert sorted(reports)==sorted(arms)
        states=3 if packets[n-251]['updates'] else 1
        assert all(len(v[1])==states and all(v[1]) and len(v[0])==3 for v in reports.values())
        final['ledger']['attempts'].append(dict(registration=commit(entry),
            arms={k:dict(status='reported',receipt=commit(reports[a])) for k,a in zip(ARMS,arms)}))
    totals=extend(start,stamp,final,stamp)
    assert totals['arm_receipts']==125 and totals['counts']['all_reports_returned']==25
    save(root/'completed.json',final)
    save(HERE/'data'/'enrollment.json',dict(receipt=stamp,prior=old_pin,submission=commit(final),
        registration=commit(start),outcomes=totals,aggregate=commit(records)))
    return totals
if __name__=='__main__':print(results(Path(sys.argv[1]))['counts']['all_reports_returned'])
