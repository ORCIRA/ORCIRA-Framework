"""Independent test overlay. All assertions concern the same fictional observation sets."""
from copy import deepcopy

def trial(original):
    case = deepcopy(original)
    n = int(case['id'])
    steps = case['steps']
    tail = steps.pop() if steps[-1]['q'] == 'handoff' else None
    def add(parent, q, answer, evidence, subject, **fields):
        step = dict(q=q,answer=answer,evidence=evidence,bindings=dict(subject=subject, **fields),review=True)
        if parent:
            steps.append({**step, 'from':parent})
            return len(steps)
        for s in steps:
            s['from'] += 1
        if tail:
            tail['from'] += 1
        for gap in case['gaps']:
            gap['after'] += 1
        steps.insert(0,{**step,'from':0})
        return 1
    if n == 1:
        change = 'Separate part membership from byte equality and completed execution.'
        p = add(1,'part','yes','Verified J01 lists A01 on the delivered M01 revision in B01.','A01',
                mailboxId='B01', messageId='M01',revisionId='M01 delivered at 09:02',partId='A01')
        # The existing equality assessment may now cite the actual part instead of delivery alone.
        steps[7]['from'] = p
        steps.insert(7,steps.pop())
        steps[8]['from'] = 8
        for s in steps[9:]:
            if s['from'] >= 8: s['from'] += 1
        tail['from'] += 1
        for gap in case['gaps']:
            if gap['after'] >= 8: gap['after'] += 1
        add(9,'use','yes','HJ01 and IL01 independently link the P01 start to the loaded F01 digest and file identity on H01.','F01',
            fileVersion='F01 digest R02',systemId='H01',processId='P01',operation='execute image')
    elif n == 2:
        change = 'A request to the right destination can be a preview. Keep the human interaction open.'
        add(1,'interaction','unknown','W02 lacks a unique L02 mapping and a human interaction record. A preview fits.','L02',
            messageId='M02',linkId='L02',requestId='W02')
    elif n == 3:
        change = 'Check instruction authenticity and settlement on their own evidence.'
        p=add(1,'confirmation','unknown','J03 and A03 establish origin. No independent confirmation covering the disputed revision is available.','INV03',
            partyId='requesting party for INV03',instructionId='INV03',revisionId='R03')
        add(p,'commit','unknown','No authoritative settlement history for R03 is in the case.','INV03',
            operationId='R03',objectId='INV03',changeId='payment settled under R03')
    elif n == 4:
        change = 'Separate rule creation, matching this message and final receipt.'
        p=add(4,'rule-match','unknown','A04 records creation and T04 shows queueing. No evaluation identifies R04 as the cause.','M04',
            ruleRevision='R04 revision 1 on B04',messageId='M04',destinationId='D04')
        add(p,'received','unknown','T04 lacks a final record and D04 has no receipt for this interval.','M04',
            contentId='M04',destinationId='D04',transferId='T04 queue at 12:13')
    elif n == 5:
        change = 'Tie an application event to the disputed session without identifying a person.'
        add(2,'session-action','yes','Independent I05 and P05 agree on issuer, audience and one-time request reference for the acceptance of S05.','S05',
            sessionId='S05',actionId='P05 acceptance',serviceId='F05')
    elif n == 6:
        change = 'Enter through identity evidence, open the existing corroboration chain and log the missing interval.'
        add(0,'Q1','yes','Issuer I06 records the six rejections P61–P66 for U06.','T06/U06',
            identityAction='reject prompts P61 to P66 for B06')
        steps[7]['from'] = 3
        add(8,'coverage','no','M06 confirms that the issuer export omits 12:08–12:10.','T06/U06',
            sourceId='I06',eventKind='successful sign-in to B06',scopeId='T06/U06')
    elif n == 7:
        change = 'Reach the privileged event from the identity entry. Check effective privileges separately.'
        add(0,'Q1','yes','J07 records G07 granting role A07 to U07 on P07.','T07/G07')
        add(3,'effective','unknown','D07 records a completed grant. No evaluation of effective controls for U07 on P07 follows.','P07',
            resourceId='P07',accessContext='T07/U07',stateId='effective A07',instantId='14:09 after grant')
    elif n == 8:
        change = 'Preserve the dashboard gap. Assess session control and the read count after the device claim fails.'
        add(4,'controller','unknown','J08 names the session and V08 the device. The offboarding dispute leaves control unresolved.','S08')
        add(8,'Q492','unknown','A08 records one read but there is no comparable baseline for C08 report reads.','T08/C08')
    elif n == 9:
        change = 'Check anonymous access directly from effective state. No sign-in assumption is needed.'
        p=add(5,'effective','yes','V9 applies inherited controls to R9 and permits anonymous reads of O9 v2 at 10:06.','Alder/A9',
            resourceId='Alder/A9/O9 v2',accessContext='anonymous',stateId='read allowed',instantId='10:06')
        add(p,'read','unknown','Only configuration records are available. No object access history covers anonymous reads.','Alder/A9/O9 v2',
            objectId='Alder/A9/O9 v2',accessContext='anonymous')
        add(6,'coverage','unknown','L9 identifies the source and window. It does not establish that each write was captured.','Alder/A9',
            sourceId='L9 control log',eventKind='policy write',scopeId='Alder/A9')
    elif n == 10:
        change = 'Test a content-specific receipt straight from the read, independently of the shared host connection.'
        add(4,'received','unknown','Receiver X10 lacks receipts. F10 contains no evidence of report D10 or job attribution.','D10',
            contentId='D10',destinationId='X10',transferId='proposed J10 transfer over F10')
    elif n == 11:
        change = 'Test the authorization decision for the actual read. Two eligible grants remain ambiguous.'
        add(10,'grant-used','unknown','V11 lists G8 and G11. R11 does not identify which was applied.','G11',
            grantId='G11',requestId='R11',resourceId='F11')
    elif n == 12:
        change = 'Keep the rejected write separate from the effective retention setting.'
        add(5,'effective','unknown','J12 establishes a rejection at 13:05. There is no independent state history for the end of the interval.','Delta/L12',
            resourceId='Delta/L12',accessContext='Delta effective retention',stateId='7 days',instantId='13:14:59')
    elif n == 13:
        change = 'Measure the outage on one connected route after ruling out the converter. Preserve distinct service and writer identities.'
        steps[7].update(q='Q493',bindings=dict(subject='S13',processId='S13'),review=True)
        steps[7]['from']=6
        steps[8].update(q='Q559',bindings=dict(subject='S13',processId='S13'),review=True)
        add(8,'recovery','unknown','A13 only covers the baseline and incident intervals. There is no later series of read results.','S13',
            serviceId='S13',populationId='Claims 100 reads',metricId='successful reads per 100',
            criterionId='return to baseline throughout follow-up',followupId='next 10 minutes')
    elif n == 14:
        change = 'A launch request and two copies of one incomplete feed still leave execution unresolved.'
        add(5,'use','unknown','R14 requests a launch. Both consoles derive from the same incomplete start feed.','F14',
            fileVersion='F14 digest D14',systemId='L14',processId='P14',operation='execute image')
        add(6,'coverage','no','The L14 recorder missed 11:03–11:06 including the proposed start.','P14',
            sourceId='L14 start feed',eventKind='execution',scopeId='L14')
    elif n == 15:
        change = 'Continue from the failed approved-build comparison to what was actually installed.'
        add(3,'use','yes','Independent J15 binds the committed I15 transaction to the staged F15 version and input digest.','F15',
            fileVersion='F15 staged digest from S15',systemId='D15',processId='P15',operation='installer input')
    elif n == 16:
        change = 'Connect the existing host corroboration path and scope a copy to one version and volume.'
        add(0,'Q2','yes','W16 process records show P16 performing the reads during the investigation window.','P16')
        add(5,'received','yes','W16-A and image M16 independently confirm a completed J16 write and exact F16 version on V16. The other 239 remain unverified.','F16',
            contentId='F16 full digest',destinationId='V16',transferId='J16')
        add(11,'approval','unknown','No approval source for this copy was supplied with the records.','F16',
            activity='J16 copy F16 to V16',approvalSource='W16 removable media register')
    elif n == 17:
        change = 'Distinguish a committed edit from authorization, source attribution and aggregate impact.'
        add(1,'commit','yes','W17 ties committed D17 revision to R17 through J17 and the change digest.','D17',
            operationId='R17',objectId='D17',changeId='J17 revision')
        add(2,'effective','unknown','An authenticated edit is present. No historical entitlement evaluation for E17 is available.','D17',
            resourceId='D17',accessContext='E17 in S17',stateId='edit allowed',instantId='09:04')
        add(6,'Q509','unknown','A single edit is confirmed. No comparable baseline of portal edit rates was retained.','P17')
    elif n == 18:
        change = 'Separate the service-wide observation from a sample request and ask whether recovery lasted.'
        p=add(1,'service-effect','yes','M18 uses comparable windows and denominators. Timeout rates were 200/10000 and 2800/20000.','C18',
            serviceId='C18',populationId='all checkout attempts',metricId='timeout rate',baselineId='Nov 5 matched sale phase')
        add(p,'recovery','unknown','No matched observations after 12:10 establish a sustained return to baseline.','C18',
            serviceId='C18',populationId='all checkout attempts',metricId='timeout rate',
            criterionId='at or below baseline',followupId='next sale phase')
    elif n == 19:
        change = 'Check approval and volume when the gateway missed the event and the proposed source was wrong.'
        add(4,'approval','unknown','The sync approval register is absent from the examined records.','F19',
            activity='H19 sync to D19',approvalSource='sync approval register')
        add(8,'Q506','unknown','N19 measured 8 MiB. No comparable baseline for H19 outbound volume was supplied.','F19')
    elif n == 20:
        change = 'Keep a possible exception separate from the failed booking check. A stable package count does not answer what the session did.'
        add(10,'approval','unknown','R20 covers bookings only. There is no independent exception record available for S20.','H20',
            activity='V20 support connection F20',approvalSource='emergency exception register')
        add(11,'session-action','unknown','E20 identifies a support channel but names no configuration operations.','S20',
            sessionId='S20',actionId='suspected configuration change during S20',serviceId='H20')
    if tail:
        steps.append(tail)
    case['change'] = change
    return case
