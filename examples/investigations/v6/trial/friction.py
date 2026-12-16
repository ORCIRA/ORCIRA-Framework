"""Manual triage of agent reports, keyed to the frozen submissions."""
from score import edges, table
import csv

groups=[
('01A1 01B2 01C1 01D2','Distinct events','Question','',
 'Count confirmed occurrences separately from possible duplicates. Preserve a lower bound when the journal is incomplete.'),
('01B1','Copy lineage','Wording','',
 'A ticket can prove import from an alert without becoming a second witness to the event. Label origin separately from corroboration.'),
('01D1','Notification link','Existing path','relation',
 'The delivered notification supports Q5 and a new relation check. Bind a request to its notification only with an explicit discriminator.'),
('02A1 02B1 02C1 02D2','Revision changes','Connection','history',
 'Test a cloud change to revision history lead using the affected object and ordered log. The initial and final settings alone conceal the reversal.'),
('02A2 02B2 02C2 02D1','Read coverage','Connection','coverage',
 'Allow a separate source and interval coverage check after a read. One successful thumbnail request cannot bound full-board access across users.'),
('03A1 03B2 03C1 03D1','Unproven file use','Connection','coverage',
 'Check source coverage when use is unknown. Do not infer a user or invite operator attribution for an unproven open.'),
('03B1','Attachment evidence','Wording','',
 'Keep the delivered-revision proof threshold. Explain which authenticated part records suffice and how an exact byte comparison differs.'),
('04B1 04C1 04D1','Member findings','Record','',
 'Retain one timestamped result per member. Distinguish stale or missing replies from negatives. Test a roll-up without one new question per device type.'),
('05A1 05C1','Attempt and destination','Connection','received',
 'Require the transfer ID, content version and immutable destination before testing receipt. A matching folder label cannot bind two workspaces.'),
('05A2 05B1','Filtered export','Connection','coverage',
 'Offer coverage for the exact destination and interval when confirmation is missing. A filtered export cannot exclude receipt.'),
('05B2','Retry identity','Record','',
 'Link both attempts to one order while preserving distinct operation, workspace and version identifiers. Do not mutate the first visit.'),
('05D1 10A2 10B2 10C2 10D2','Dispatch and receipt','Connection','stage',
 'Offer stage from a bound request or commit. Queueing, dispatch and receipt need separate tests. Missing output pages leave dispatch open.'),
('06A1 06B1 06C1 06D1','Asset identity','Connection','relation',
 'Test a typed identifier relationship at each observation time. Editable names and manually entered tags are weaker than hardware serials.'),
('06A2 06B2 06C2 06D2','Physical custody','Question','',
 'An account assignment is not proof of a device handoff. A custody finding needs a serial-bound transfer record. Keep this one unresolved.'),
('07A1 07B1 07C1','Temporal coincidence','Evidence','',
 'A shared account and nearby timestamps do not link rejected prompts to a refresh. Preserve separate events unless a reliable join appears.'),
('08A1 08D1','Failed transaction','Existing path','recoverable',
 'A canceled transfer identifies no recovery copy. Start a separate lead from an actual copy and a matching version.'),
('08A2 08C1','New transfer','Record','',
 'Store the late voucher as a new event for CX86. Reuse the version and destination with evidence, keeping CX85 unchanged.'),
('08B1 08C2','Recovery check','Connection','recoverable',
 'Test a receipt to recovery lead only for an identified copy and version. A matching digest in transit cannot prove a later read.'),
('09B1 09C1','Observed recovery','Wording','',
 'Separate the first documented passing interval from the first actual passing interval. The gap prevents the latter conclusion.'),
('10A1 10B1 10C1 10D1','Session controller','Connection','controller',
 'When a request identifies a session, allow a scoped control check without requiring a separate login. A shared assignment leaves the person unknown.'),
('10A3 10B3','Receipt mismatch','Connection','relation',
 'Allow rejection of an unrelated receipt separately from delivery. A sampled export does not exclude a matching receipt elsewhere.')]
def triage(review):
    tags={}
    for keys,label,kind,target,decision in groups:
        for k in keys.split():
            assert k not in tags
            tags[k]=(label,kind,target,decision)
    rows=[]
    with (review/'friction.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            k=r['packet'][1:]+r['agent']+r['report']
            label,kind,target,decision=tags.pop(k)
            if target:assert (r['question'],r['answer'],target) not in edges,k
            rows.append(dict(**r,theme=label,category=kind,candidateTarget=target,directArrow='absent' if target else '',assessment=decision))
    assert len(rows)==57 and not tags
    table(review/'diagnoses.csv',rows)
    return rows
