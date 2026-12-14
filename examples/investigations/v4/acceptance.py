"""Regression expectations, reviewed independently of the definitions and fixture generator.

Each line names the exact visits and expected outcomes required by one original
follow-up, in its original order. Multiple visits to a question are distinct.
"""
from datetime import datetime
from gaps import judgments

# Every test is checked against the serialized, validated record.
TESTS = {
 '01': [('8:part+ 21:inventory?', 'Retain each revision, recipient and part. Only B01 is evidenced.'),
        ('20:use+ 22:use? 23:use? 24:operator?', 'Separate execution from preview, open and human control.'),
        ('25:behavior?', 'Evaluate destructive modification against benign processing without inferring harm from execution.')],
 '02': [('12:relation?', 'Map the delivered URL and any rewriting separately from the initiator.'),
        ('11:interaction?', 'An automated preview remains possible.'),
        ('13:submitted?', 'Look for acceptance metadata independently of a sign-in. No contents are required.')],
 '03': [('9:confirmation? 11:difference?', 'Compare exact instructions separately from trusted confirmation.'),
        ('12:approval?', 'Bind the invoice revision, beneficiary, amount and register.'),
        ('13:stage? 14:stage? 15:stage? 16:stage? 17:stage?', 'Record amendment, release, settlement, reversal and cancellation separately.')],
 '04': [('9:rule-match?', 'Distinguish creating a rule from applying it to a message.'),
        ('11:inventory?', 'Bound the message population by rule version and active period. Other recipients remain unverified.'),
        ('10:received?', 'The queue record does not establish arrival.')],
 '05': [('10:session-action+ 11:inventory?', 'Retain the one linked operation and the gap in cross-service coverage.'),
        ('9:controller? 12:assignment?', 'Delegation is distinct from control of a disputed session.')],
 '06': [('3:Q171+ 8:Q1- 9:Q589-', 'Check a separate successful sign-in without inferring exclusion.'),
        ('10:Q8? 12:coverage-', 'Expose the missing interval and lack of an independent record.')],
 '07': [('13:effective? 14:history? 15:inventory? 16:grant-used?', 'Separate activation time, resource scope and actual exercise.'),
        ('11:approval- 17:approval?', 'Preserve the ticket mismatch while checking the exception register separately.')],
 '08': [('10:controller? 12:assignment? 13:reconciled?', 'Conflicting contract assertions cannot establish assignment or human control.'),
        ('14:coverage- 15:history? 16:history?', 'Use a distinct 90-day lookback for sign-ins and assignment changes.'),
        ('8:Q425- 11:Q492?', 'A rejected device leaves the report comparison available.')],
 '09': [('9:effective+ 10:read?', 'Check actual anonymous access from the effective setting without a principal event.')],
 '10': [('4:read+ 12:received?', 'Check receipt independently of the network observation.'),
        ('13:relation? 14:relation?', 'Separately test job ownership and content attribution for the same flow.')],
 '11': [('13:grant-used?', 'An authorized operation does not distinguish two eligible grants.')],
 '12': [('5:Q188- 7:effective?', 'Keep a rejected write distinct from the later state.')],
 '13': [('6:Q426- 8:Q493+', 'Measure availability after the named source was ruled out.'),
        ('11:inventory? 12:relation? 13:recoverable?', 'Keep the 92 failed reads distinct from version attribution and recovery verification.')],
 '14': [('10:use?', 'A launch request and incomplete recorder cannot prove a start.'),
        ('7:Q590- 8:Q9? 11:coverage- 12:reconciled?', 'Join the failed exclusion and duplicate feed while retaining a single origin.')],
 '15': [('3:Q184- 12:use+', 'A mismatch can lead to a verified installation.'),
        ('13:difference? 14:difference? 15:difference? 16:inventory?', 'Test each custody boundary and enumerate clients without inferring fleet-wide exposure.')],
 '16': [('14:received+ 16:inventory?', 'One verified write and 239 unknown destinations account for all 240 source slots.'),
        ('15:approval? 17:operator?', 'Verify authorization and operator separately from process identity.')],
 '17': [('11:commit+', 'Independent evidence establishes the committed change.'),
        ('6:Q430? 13:Q509?', 'A missing device identity leaves service comparison available.'),
        ('12:effective?', 'Check historical entitlement independently of the edit.')],
 '18': [('9:service-effect+', 'A population-level starting point works without a request identifier.'),
        ('11:comparison? 12:comparison? 13:comparison?', 'Compare matched demand, completions and capacity independently.'),
        ('10:recovery? 14:stable?', 'The first stable period stays unresolved without follow-up samples.')],
 '19': [('4:Q82+ 15:approval?', 'An independent connection can lead to approval review.'),
        ('8:Q439- 16:Q506?', 'Assess volume even after rejecting the proposed owner.'),
        ('17:relation? 18:relation+ 19:relation?', 'Socket ownership is known. File input and transferred contents are not established.')],
 '20': [('9:approval- 14:approval?', 'Keep the expired booking and exception register separate.'),
        ('15:session-action? 16:inventory? 20:commit?', 'Track session operations independently of final changes.'),
        ('17:history? 18:history? 19:history?', 'Check intermediate configuration, account and file history for reversals.')]
}

def requirements(text):
    for spec in text.split():
        number,tail=spec.split(':')
        yield int(number),tail[:-1],{'+':'yes','-':'no','?':'unknown'}[tail[-1]]


def check_scope(cid,visits,assessments,observations):
    def value(i,k):
        v=visits[i-1]
        return v['metadata']['subjectLabels'][v['subjectBindings'][k]]
    def proof(i):
        return observations[i-1]['metadata']['accounting']
    def values(key,*steps):
        return {value(i,key) for i in steps}
    def linked(i,*sources):
        assert {assessments[s-1]['id'] for s in sources} <= {p['entryId'] for p in assessments[i-1]['inputs']}
    if cid=='01':
        assert values('operation',20,22,23)=={'execute image','preview','open in viewer'}
        assert len(values('fileVersion',20,22,23))==1
        assert proof(21)['counts']['yes']==1 and not proof(21)['complete']
    if cid=='02':
        assert value(12,'rightId')==value(13,'interactionId')==value(11,'requestId')
    if cid=='03':
        assert values('stageId',13,14,15,16,17)=={'instruction changed','released','settled','reversed','cancelled'}
        assert values('revisionId',9,13,14,15,16,17)=={'R03'}
        assert 'beneficiary and amount' in value(12,'activity')
    if cid in ('07','20'):
        a,b=(11,17) if cid=='07' else (9,14)
        assert len(values('approvalSource',a,b))==2 and len(values('activity',a,b))==1
    if cid=='08':
        assert proof(13)['reason']=='conflict' and proof(13)['independentOrigins']==2
        t=visits[13]['timeContext']
        assert all(visits[i-1]['timeContext']==t for i in [15,16])
        assert (datetime.fromisoformat(t['end'])-datetime.fromisoformat(t['start'])).total_seconds()==90*86400
    if cid=='09':
        assert not any(v['questionId'].endswith(':Q1') for v in visits)
        assert value(10,'accessContext')=='anonymous'
    if cid in ('10','19'):
        a,b=('13','14') if cid=='10' else ('18','19')
        assert 'F'+cid in values('rightId',int(a),int(b)) | values('leftId',int(a),int(b))
        assert value(int(a),'rightId')=='F'+cid
        assert value(int(b),'leftId' if cid=='10' else 'rightId')=='F'+cid
    if cid=='13':
        assert proof(11)['counts']['unknown']==92
        linked(12,5,8,11)
    if cid=='14':
        assert proof(12)['independentOrigins']==1 and proof(12)['outcome']=='unknown'
        linked(12,7,8,10,11)
    if cid=='15':
        assert value(13,'afterId')==value(14,'beforeId') and value(14,'afterId')==value(15,'beforeId')
    if cid=='16':
        p=proof(16)
        assert p['counts']==dict(yes=1,no=0,unknown=239) and len(set(x['member'] for x in p['rows']))==240
        assert [x['member'] for x in p['rows'] if x['outcome']=='yes']==['F16']
        linked(16,3,10,14)
    if cid=='18':
        assert values('measure',11,12,13)=={'demand composition','completed checkouts','available capacity'}
        assert proof(14)['changed']=='yes' and proof(14)['recovered']=='unknown' and proof(14)['recovery_start'] is None
    if cid=='20':
        assert values('stateKind',17,18,19)=={'configuration','account','file'}
        linked(20,15,16)


def evaluate(case,record):
    cid=case['id']
    entries=record['entries']
    rows=lambda kind:[e for e in entries if e['type']==kind]
    visits=rows('QuestionInstance')
    answers=rows('Assessment')
    obs=rows('Observation')
    decisions=rows('Decision')
    assert len(visits)==len(answers)==len(decisions)==len(obs)==len(case['steps'])
    for i,(s,v,a,o,d) in enumerate(zip(case['steps'],visits,answers,obs,decisions)):
        assert v['id']==a['targetInstanceId']==d['targetInstanceId']
        assert a['id']==d['selectedAssessmentId'] and a['outcome']==s['answer']
        assert o['statement']==s['evidence'] and v['questionId'].split(':')[-1]==s['q']
        assert {r['entryId'] for r in a['inputs']}=={o['id'],*(answers[j-1]['id'] for j in s.get('inputs',[]))}
        if s.get('proof'):
            assert o['metadata']['accounting']==s['proof']
        if s['from']:
            prev=decisions[s['from']-1]
            assert v['origin']['originDecisionId']==prev['id']
            assert any(x['targetInstanceId']==v['id'] for x in prev['selections'])
        else:
            assert i==0 and v['origin']['kind']=='entry'
    check_scope(cid,visits,answers,obs)
    result=[]
    assert len(TESTS[cid])==len(case['gaps'])==len(judgments[cid])
    for i,((expected,note),gap,old) in enumerate(zip(TESTS[cid],case['gaps'],judgments[cid]),1):
        required=list(requirements(expected))
        def satisfied(actual):
            return all(visits[n-1]['questionId']=='urn:orcira:core:'+q and actual[n-1]==a for n,q,a in required)
        actual=[a['outcome'] for a in answers]
        assert satisfied(actual), (cid,expected)
        for n,_,a in required:
            for wrong in {'yes','no','unknown',None}-{a}:
                bad=actual.copy()
                bad[n-1]=wrong
                assert not satisfied(bad)
        result.append(dict(case=cid,gap=i,previous=old[0],question=gap['need'],finding=note,
            steps=[n for n,q,a in required],outcomes=[a for n,q,a in required],checks=len(required)*3))
    return result
