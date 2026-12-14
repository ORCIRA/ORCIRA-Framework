"""Reviewer judgments. These measure coverage of the question, never truth of an incident."""
from collections import Counter
from csv import DictWriter

judgments = {
'01': [
 ('partial','part','Delivered part membership is testable. Trace each message revision and recipient separately.'),
 ('partial','use','The execution link is testable. Separate preview, open and operator findings still need their own visits.'),
 ('open','','A byte match and execution do not establish harm. Test a specific adverse behavior against a benign explanation using Q214. Do not add a blanket maliciousness verdict.')],
'02': [
 ('partial','interaction','The prompt requires request mapping. A separate mapping step would preserve the difference between a verified redirect and a verified click.'),
 ('covered','interaction','The human interaction question has its own unknown result when a preview also fits.'),
 ('open','','Evaluate a scoped submission record independently of a subsequent sign-in. Keep submitted contents out of Core.')],
'03': [
 ('partial','confirmation','Independent confirmation is testable. An explicit comparison with the trusted prior instruction remains.'),
 ('open','','Scope approval to this invoice revision and amount. Approval of the mail sign-in answers a different question.'),
 ('partial','commit','Settlement can be tested. Separate release, cancellation and reversal events need linked operations.')],
'04': [
 ('covered','rule-match','The rule version, message and destination now identify one attempted forward. A queue event cannot prove which rule caused it.'),
 ('open','','Add a bounded affected-message inventory with exclusions and missing intervals.'),
 ('covered','received','A specific transfer and destination can be examined independently of the queue. Preserve unknown while the receipt is absent.')],
'05': [
 ('partial','session-action','A named application event can be linked. An inventory of all session actions still requires a bounded search.'),
 ('open','','Check assignment or delegation history independently of the account and session. The dispute is not evidence of a specific operator.')],
'06': [
 ('covered','Q1','A separate principal and application search can start directly from Q171. The negative search does not exclude a sign-in.'),
 ('covered','coverage','The missing two minutes are tested explicitly. Q8 separately records the unavailable independent ledger.')],
'07': [
 ('partial','effective','Effective permission can be evaluated for one instant. First activation and actual exercise require a timeline and a named operation.'),
 ('open','','Retain each alternative register check as its own assessment of the grant. Do not overturn the original ticket result.')],
'08': [
 ('partial','controller','Control is now testable after independent confirmation. Account assignment at that time is a separate question.'),
 ('open','','A 90-day inactivity claim needs its own coverage period, distinct from the sign-in window.'),
 ('covered','Q492','An impact comparison can now follow the device refutation. The missing baseline leaves it unknown.')],
'09': [('covered','read','The read question is available both directly and from effective state with anonymous access as context.')],
'10': [
 ('covered','received','Read evidence supports opening a separate destination receipt inquiry. The gap cannot establish a transfer.'),
 ('open','','Correlate the job with a specific flow and content. Host and timing alone cannot distinguish concurrent work.')],
'11': [('covered','grant-used','The decision can be checked against a named grant. Two eligible grants do not identify which one was used.')],
'12': [('covered','effective','The state check can proceed even when a write is rejected. Historical state still needs its own evidence.')],
'13': [
 ('covered','Q493','The measured decline remains available after ruling out the named technical source.'),
 ('open','','Match failed reads to changed versions and assess recovery-copy readability. A service-wide recovery measure cannot establish individual restorability.')],
'14': [
 ('covered','use','A verified pre-start block would contradict use. Missing coverage still yields unknown.'),
 ('open','','Create one explicit reconciliation record for the failed exclusion and the copied feed. Do not count consoles as independent witnesses.')],
'15': [
 ('covered','use','A mismatched version can now be followed to its exact installation.'),
 ('open','','Compare custody records and affected clients per version. A mismatch at one endpoint cannot locate the divergence.')],
'16': [
 ('partial','received','One completed write can be proven. A manifest reconciling all 240 reads and potential writes remains.'),
 ('partial','approval','The named approval can be tested. Process identity does not resolve operator identity.')],
'17': [
 ('covered','commit','Request acceptance and a committed revision are separately testable. A later reversal would be another assessment.'),
 ('covered','Q509','The lack of a device attribution no longer blocks a metric comparison. The missing baseline remains explicit.'),
 ('covered','effective','A historical entitlement evaluation can be requested independently of the operation. No entitlement is inferred.')],
'18': [
 ('covered','service-effect','A service and population can be bound without a sample request ID. The main trace also exercises a request-led route.'),
 ('open','','Compare matched cohorts, demand composition, completion rates and capacity. The observed rate change cannot identify the cause.'),
 ('partial','recovery','Sustained recovery can be tested over a declared period. Finding the earliest stable interval requires repeated measurements.')],
'19': [
 ('covered','approval','An independently validated connection can lead directly to the scoped register check.'),
 ('covered','Q506','A rejected source still permits the baseline comparison. The example lacks comparable counters.'),
 ('open','','Bind the host read and process to this exact object and transfer. A byte count is insufficient.')],
'20': [
 ('covered','approval','The exception register is checked separately from the scheduled booking. The missing register cannot support a denial.'),
 ('partial','session-action','A particular action can be investigated. A bounded inventory of committed changes is still needed.'),
 ('open','','Test version history over the session. Identical counts at both ends can conceal changes and reversals.')]
}

def export(cases,dest):
    rows=[]
    for c in cases:
        notes=judgments[c['id']]
        assert len(notes)==len(c['gaps'])
        for g,(status,node,why) in zip(c['gaps'],notes):
            assert not node or any(s['q']==node for s in c['steps'])
            rows.append(dict(caseId=c['id'],after=c['steps'][g['after']-1]['q'],question=g['need'],
                             reason=g['why'],coverage=status,testedAt=node,assessment=why))
    with (dest/'gaps.csv').open('w',newline='') as f:
        w=DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    print('Follow-up review',dict(Counter(r['coverage'] for r in rows)))
