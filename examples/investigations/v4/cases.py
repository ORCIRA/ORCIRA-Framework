"""Authored defensive test traces. Only observed facts from the original twenty cases are used."""
from copy import deepcopy
from trials import trial
from evidence import reconcile_claim
from timeline import assess_timeline
from inventory import reconcile


def interval(begin,end):
    return dict(status='bounded',start=begin,end=end)


def extend(original):
    case=trial(deepcopy(original))
    n=int(case['id'])
    steps=case['steps']
    if steps[-1]['q']=='handoff':
        steps.pop()
    prior=len(steps)

    def visit(parent,key,subject,labels,observation,answer='unknown',*,also=(),period=None,proof=None):
        assert 0<parent<=len(steps) and all(0<i<=len(steps) for i in also)
        assert answer in ('yes','no','unknown')
        step=dict(q=key,answer=answer,evidence=observation,bindings=dict(subject=subject,**labels),
                  inputs=sorted({parent,*also}),review=True,foundation=True)
        step['from']=parent
        if period:
            step['window']=period
        if proof is not None:
            step['proof']=proof
        steps.append(step)
        return len(steps)

    def manifest(parent,population,inclusion,disposition,source,members,observations,note,*,also=(),complete=False):
        proof=reconcile(members,observations,complete)
        return visit(parent,'inventory',population,dict(populationId=population,inclusionRule=inclusion,
            disposition=disposition,sourceId=source),note,proof['outcome'],also=also,proof=proof)

    def finding(member,origin,record):
        return dict(id=record,member=member,origin=origin,reference=record,outcome='yes')

    def relate(parent,left,right,kind,test,note,answer='unknown',also=()):
        return visit(parent,'relation',left,dict(leftId=left,rightId=right,relationKind=kind,
                    discriminator=test),note,answer,also=also)

    def history(parent,entity,state,action,source,note,*,period=None,also=()):
        return visit(parent,'history',entity,dict(entityId=entity,stateKind=state,transitionKind=action,
                    historySource=source),note,period=period,also=also)

    def claim(parent,key,scope,obs,note,also):
        rows=[dict(id=i,claim=key,origin=origin,reference=ref,outcome=result,covered=covered)
              for i,origin,ref,result,covered in obs]
        proof=reconcile_claim(key,rows)
        return visit(parent,'reconciled',scope,dict(claimId=key,scopeId=scope,
            evidenceSet=' + '.join(r['id'] for r in rows)),note,proof['outcome'],also=also,proof=proof)

    if n==8:
        case['scope']+=' Assess prior activity in the 90 days immediately before S08 separately.'
    if n==18:
        case['scope']+=' Assess sustained recovery through 12:20 UTC as a distinct follow-up.'
    if n==1:
        manifest(8,'M01 delivered copies','each revision, mailbox and MIME part','contains A01','J01',
            ['B01/M01 delivered 09:02/A01'],[finding('B01/M01 delivered 09:02/A01','mailbox','J01')],
            'The B01 revision included A01. No complete recipient or revision manifest is available.',also=[1,3])
        for operation in ('preview','open in viewer'):
            visit(9,'use','F01',dict(fileVersion='F01 digest R02',systemId='H01',
                  processId='unresolved viewer for F01',operation=operation),
                  'The retained evidence establishes execution. It does not resolve a separate '+operation+' of F01.')
        visit(20,'operator','P01',dict(operationId='P01 launch',systemId='H01',operatorBasis='interactive launch provenance'),
              'HJ01 and IL01 identify the process and image. Neither identifies the initiating human.',also=[10,14])
        visit(20,'behavior','F01',dict(artifactVersion='F01 digest R02',systemId='H01',
              criterion='P01 caused a destructive change to a protected document',
              alternative='ordinary document processing without destructive change'),
              'Execution is established. No protected-object history connects P01 to a destructive change.',also=[12,14])
    elif n==2:
        p=relate(1,'M02/L02','W02','delivered URL to request','rewrite and redirect chain plus client reference',
                 'W02 shares a destination. No unique rewrite or client trail connects it to L02.',also=[3,5])
        visit(p,'submitted','W02',dict(interactionId='W02',serviceId='AP02',submissionKind='form metadata only'),
              'No AP02 acceptance record was supplied. The sign-in search cannot decide whether a form was submitted.',also=[11])
    elif n==3:
        visit(1,'difference','INV03',dict(beforeId='trusted instruction before R03',afterId='R03',
              fieldSet='beneficiary, amount and payment destination'),
              'J03 retains R03. The trusted prior version is missing, so its changed fields cannot be verified.',also=[9])
        visit(1,'approval','INV03/R03',dict(activity='INV03 R03 exact beneficiary and amount',
              approvalSource='accounts payable instruction register'),
              'The email submission audit cannot substitute for the invoice approval register. No matching scope can be verified.',also=[5,9])
        for stage in ['instruction changed','released','settled','reversed','cancelled']:
            visit(1,'stage','INV03/R03',dict(transactionId='INV03',revisionId='R03',stageId=stage,
                  registerId='payment history for INV03'),f'The authoritative history for “{stage}” is unavailable. No stage is inferred from another.',also=[9,10])
    elif n==4:
        manifest(4,'B04 messages during R04 revision 1','messages during effective periods, excluding inactive versions',
                 'matched R04 for D04','A04, J04 and partial T04',['M04/R04 revision 1/D04'],[],
                 'M04 was queued. Its match is unresolved. No complete rule timeline, list of exclusions or other-message history exists.',also=[6,9,10])
    elif n==5:
        manifest(2,'T05/S05 actions','all services in the session window','verified session association','I05 and P05',
                 ['F05/P05'],[finding('F05/P05','F05','P05')],
                 'P05 establishes the portal acceptance alone. Other services and changes remain unenumerated.',also=[5,10])
        visit(2,'assignment','S05',dict(principalId='T05/U05',partyId='authorized operator of U05',
              activity='S05 portal access',assignmentKind='assignment or delegation'),
              'The issuer and portal do not supply assignment history. D05 disputes control. Delegation and operator identity remain separate.',also=[9])
    elif n==7:
        history(3,'T07/U07','A07 on P07','first effective activation','entitlement history',
                'The commit at 14:09 does not establish propagation or the first effective instant.',also=[13])
        manifest(3,'U07 effective privileges','resources accessible through A07','A07 effective on that resource',
                 'D07 and K07',['P07'],[],'P07 has a direct grant. Effective permissions and the resource population remain unverified.',also=[13])
        visit(3,'grant-used','E07',dict(grantId='E07',requestId='candidate exercise of A07 on P07',resourceId='P07'),
              'No exercise request or access decision for the grantee is available. A grant record cannot establish use.',also=[13])
        visit(3,'approval','T07/U07',dict(activity='O07 grant A07 on P07',approvalSource='privileged role exception register'),
              'C07 covers only read access. The separate exception register was not supplied. Both findings stand.',also=[11])
    elif n==8:
        visit(4,'assignment','T08/C08',dict(principalId='T08/C08',partyId='contractor for C08',activity='P08 sign-in S08',
              assignmentKind='effective assignment at 16:11'),'H08 reports offboarding while E08 reports extension. Neither proves effective account assignment.',also=[10])
        claim(4,'contract continued at 16:11','T08/C08',
              [('offboarding','HR','H08','no',True),('extension','sponsor','E08','yes',False)],
              'H08 and E08 conflict on contract continuity. Both assertions remain visible. No effective roster resolves the disagreement.',[9,12])
        window=interval('2026-08-10T16:11:00Z','2026-11-08T16:11:00Z')
        visit(4,'coverage','T08/C08',dict(sourceId='I08',eventKind='P08 successful sign-in',scopeId='T08/C08 prior 90 days'),
              'M08 establishes a gap starting at 16:05, inside the 90-day lookback. The dashboard cannot exclude earlier activity.',
              'no',period=window,also=[1,2])
        for state in ['prior sign-in activity','assignment or entitlement']:
            history(4,'T08/C08',state,'any change before S08','I08 and assignment records',
                    'The dashboard has a material gap and the historical record is incomplete for '+state+'.',period=window,also=[14])
    elif n==10:
        p=relate(6,'Birch/W10/J10','F10','connection owner','workload-specific connection receipt',
                 'N10 was shared. L10 lacks job identity and another workload could own F10.',also=[4,7])
        relate(p,'F10','O10 v4/D10','content on transfer','transfer-specific content digest',
               'No transfer record binds D10 to F10. Delivery and process attribution cannot fill this gap.',also=[4,12])
    elif n==13:
        manifest(8,'Claims failures','failed reads for the same 100 sampled files','failure mapped to a changed version',
                 'A13, W13 and J13',[f'unnamed failed read {i}' for i in range(1,93)],[],
                 'A13 establishes 92 failures in aggregate. The ordinal slots count observations only. The affected file identities remain missing.',also=[3,5])
        p=relate(8,'A13 failed reads','J13 changed versions','failed read of a changed version',
                 'volume, file version, read receipt and time','The two totals have no per-file join. An overlap cannot be inferred.',also=[5,11])
        visit(p,'recoverable','Claims',dict(objectVersion='unresolved failed Claims version',
              copyId='last known good Claims copy',criterion='successful read of the verified required version'),
              'No per-version recovery copy or read verification was provided. Declining availability cannot establish recoverability.',also=[10])
    elif n==14:
        claim(6,'P14 executed F14','L14/P14',[
             ('retained-search','start feed','L14 archive','no',False),
             ('console-copy','start feed','L14 archive','unknown',False)],
             'The unsuccessful search lacks 11:03–11:06. The second console repeats the same source. The requested launch remains unresolved.',[5,7,8,9,10,11])
    elif n==15:
        for left,right in [('publisher 7.4','distributor 7.4'),('distributor 7.4','C15'),('C15','D15/F15')]:
            visit(9,'difference','F15',dict(beforeId=left,afterId=right,fieldSet='stable channel, platform, digest and size'),
                  'No comparable authenticated bytes at both '+left+' and '+right+'. The endpoint mismatch cannot localize the divergence.',also=[3,10,12])
        manifest(9,'release 7.4 clients','stable desktop clients receiving this release','exact F15 bytes installed','I15 and J15',
                 ['D15'],[finding('D15','package journal','J15')],
                 'D15 installed F15. No fleet-wide distribution inventory was supplied.',also=[12])
    elif n==16:
        members=['F16']+[f'B16 ordinal {i:03d}' for i in range(2,241)]
        manifest(5,'B16 source reports','240 distinct full reads by P16','same version written to V16','B16 and W16-A',
                 members,[finding('F16','W16 write audit','W16-A')],
                 'B16 names a bounded count of 240 reports. F16 has a verified write. The 239 other slots have no destination finding.',
                 complete=True,also=[3,10,14])
        visit(11,'operator','J16',dict(operationId='J16 copy F16',systemId='W16',operatorBasis='operator record for P16'),
              'P16 and account A16 are known. No independent human operator record identifies who initiated the copy.',also=[2,14,15])
    elif n==18:
        for measure,unit in [('demand composition','attempts per demand class'),('completed checkouts','completed per attempt'),
                            ('available capacity','available worker seconds')]:
            visit(9,'comparison','C18',dict(cohortId='all C18 checkout attempts in matched sale phase',
                  measure=measure,unit=unit,baselineId='Nov 5 12:00 to 12:10 UTC',method='same phase and counting rules'),
                  f'M18 reports timeouts and attempts. It lacks matched {measure} observations. Neither hostile demand nor a capacity change is established.',also=[7])
        def bin(day,rate):
            return dict(start=f'2026-11-{day}T12:00:00Z',end=f'2026-11-{day}T12:10:00Z',cohort='C18/all checkout attempts',
                        metric='timeouts',unit='percent',method='timeouts per checkout attempt',evidence='M18 Nov '+day,
                        value=rate,clock_verified=True)
        series=assess_timeline(bin('05',2),('2026-11-12T12:00:00Z','2026-11-12T12:20:00Z'),[bin('12',14)],
                               minimum_seconds=600,criterion='at_or_below')
        visit(9,'stable','C18',dict(serviceId='C18',metricId='timeout rate',populationId='all checkout attempts',
              baselineId='Nov 5 matched sale phase',threshold='at or below 2 percent',minimumDuration='PT10M'),
              'M18 shows a rise from 2% to 14%. No 12:10–12:20 measurements establish a first stable interval.',
              series['recovered'],also=[7,10],proof=series,period=interval('2026-11-12T12:00:00Z','2026-11-12T12:20:00Z'))
    elif n==19:
        p=relate(7,'B19','P19','process read file','read receipt and exact file version',
                 'Neither A19 nor K19 supplies a B19 read receipt.',also=[10,11])
        r=relate(p,'P19','F19','socket ownership','typed endpoints, ports and socket lifetime',
                 'Independent K19 and N19 bind P19 to F19 by the unique matching socket lifetime. This says nothing about B19.','yes',also=[4,7])
        relate(r,'B19','F19','content on transfer','file digest and transfer identifier',
               'N19 records byte counts without a B19 digest or transfer receipt. Ownership alone cannot identify the content.',also=[p,14])
    elif n==20:
        manifest(11,'S20 support actions','all operations in the bounded support session',
                 'verified action and resulting state','E20 and H20 change records',[],[],
                 'E20 proves the session. No complete list of operations or resulting changes is available.',also=[5,15])
        for state in ['configuration','account','file']:
            history(5,'H20',state,'any change including later reversals','H20 version history for '+state,
                    'No intermediate '+state+' history is supplied. Identical package counts at the endpoints cannot exclude a change and reversal.',also=[7,15,16])

        visit(15,'commit','H20',dict(operationId='suspected configuration change during S20',objectId='H20',
              changeId='configuration revision during S20'),
              'The support session does not identify any completed configuration write. No version history confirms one.',also=[16,17])
    case['priorSteps']=prior
    # A handoff accounts for the entire set, even where one parent opened the review.
    parent=len(steps)
    if n==17:
        parent=11
    visit(parent,'handoff','Case '+case['id'],{},
          'The generated handoff indexes each prior assessment and its evidence, time bounds, limitations and unresolved findings. No closure is asserted.',
          'yes',also=range(1,parent) if parent==len(steps) else [i for i in range(1,len(steps)+1) if i!=parent])
    return case
