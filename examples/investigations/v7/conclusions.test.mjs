// node --test examples/investigations/v7/conclusions.test.mjs
import assert from 'node:assert/strict';
import test from 'node:test';
import {build,byName,exchange} from './fixtures.mjs';
import {checkConclusions} from './conclusions.mjs';

const id=k=>'urn:orcira:trace:join:'+k;
const interval={status:'bounded',start:'2026-01-01T00:00:00Z',end:'2026-01-01T00:30:00Z'};
const entry=(t,k)=>t.record.entries.find(e=>e.id===id(k));
const claim=t=>t.record.metadata.conclusions[0];
const need=t=>t.plan.conclusions[0];
const checkClaim=t=>checkConclusions(t.record,t.plan);
const result={status:'pass',reasons:[]};

function fixture(single=false,outcome='yes'){
  const t=build('join',{root:'urn:orcira:core:Q1',path:single?[]:[byName.get('Q1-yes-Q5')],end:outcome});
  const subject=single?id('Identity-subject'):[id('Identity-subject'),id('Email-subject')];
  const header={claimId:'C1',scope:{subject,interval},outcome,
    proposition:single?'The identity record exists.':'The identity and delivery records both exist.'};
  const role={yes:'supports',no:'contradicts',unknown:'context'}[outcome];
  t.plan.conclusions=[structuredClone({...header,inputs:[
    {entryId:id('a1'),visitId:id('v1'),role,expectedOutcome:outcome,exhibitIds:['E1']},
    ...single?[]:[{entryId:id('a2'),visitId:id('v2'),role:'supports',expectedOutcome:'yes',exhibitIds:['E2']}]
  ],...single?{}:{independent:[['E1','E2']]}})];
  entry(t,'r1-0').metadata.exhibitId='E1';
  if(!single)entry(t,'r2-0').metadata.exhibitId='E2';
  t.record.metadata={conclusions:[structuredClone({...header,recordedAt:t.record.recordedAt,inputs:[
    {entryId:id('a1'),role},...single?[]:[{entryId:id('a2'),role:'supports'}]
  ]})]};
  return t;
}

for(const outcome of ['yes','no','unknown'])test('one exhibit can support a scoped '+outcome+' assessment',async()=>{
  const t=fixture(true,outcome);
  await exchange(t);
  assert.deepEqual(checkClaim(t),result);
});

test('a join can cite several scoped visits in either order',async()=>{
  const t=fixture();
  const narrower={...interval,start:'2026-01-01T00:10:00Z'};
  entry(t,'v2').timeContext=entry(t,'v2').parameterBindings.window=narrower;
  t.plan.visits[id('v2')].window=structuredClone(narrower);
  entry(t,'o2-0').eventTime=entry(t,'o1-0').metadata.links[0].interval=narrower;
  claim(t).inputs.reverse();
  await exchange(t);
  assert.deepEqual(checkClaim(t),result);
});

test('contrary material stays visible but cannot supply planned support',async()=>{
  const t=fixture(true);
  const ref=structuredClone(entry(t,'r1-0')),obs=structuredClone(entry(t,'o1-0'));
  ref.id=id('r1-1');
  ref.description='Synthetic counterexample';
  ref.metadata.exhibitId='E2';
  ref.metadata.materialId=id('other-material');
  obs.id=id('o1-1');
  obs.evidenceRefIds=[ref.id];
  obs.statement='The counterexample contradicts the original observation.';
  ref.recordedAt=obs.recordedAt;
  t.record.entries.splice(t.record.entries.indexOf(entry(t,'a1')),0,ref,obs);
  const inputs=entry(t,'a1').inputs;
  inputs.push({entryId:obs.id,role:'contradicts'});
  await exchange(t);
  assert.deepEqual(checkClaim(t),result);
  inputs[0].role='contradicts';
  inputs[1].role='supports';
  await exchange(t);
  assert.equal(checkClaim(t).status,'review');
});

test('independence applies to the named exhibits of the planned claim only',async()=>{
  const t=fixture();
  const s=fixture(true);
  const second=claim(s),secondPlan=need(s);
  second.claimId=secondPlan.claimId='C2';
  t.record.metadata.conclusions.push(second);
  t.plan.conclusions.push(secondPlan);
  entry(t,'r2-0').metadata.materialId=entry(t,'r1-0').metadata.materialId;
  await exchange(t);
  assert.equal(checkClaim(t).status,'review');
  delete need(t).independent;
  assert.deepEqual(checkClaim(t),result);
});

// These changes leave the historical exchange, composition and route checks intact.
for(const [name,change] of Object.entries({
  noPlan:t=>delete t.plan.conclusions,
  emptyPlan:t=>t.plan.conclusions=[],
  missingClaim:t=>delete t.record.metadata.conclusions,
  unplannedClaim:t=>t.record.metadata.conclusions.push({...claim(t),claimId:'extra'}),
  duplicatePlan:t=>t.plan.conclusions.push(need(t)),
  duplicateClaim:t=>t.record.metadata.conclusions.push(claim(t)),
  swappedClaim:t=>claim(t).claimId='C3',
  changedText:t=>claim(t).proposition='The records establish causation.',
  changedOutcome:t=>claim(t).outcome='unknown',
  illegalOutcome:t=>claim(t).outcome=need(t).outcome='maybe',
  contraryOnly:t=>claim(t).outcome=need(t).outcome='no',
  changedSubject:t=>claim(t).scope.subject.reverse(),
  unrelatedSubject:t=>claim(t).scope.subject=need(t).scope.subject=id('Email-subject'),
  driftedWindow:t=>claim(t).scope.interval.end='2026-02-01T00:00:00Z',
  outsideWindow:t=>claim(t).scope.interval.start=need(t).scope.interval.start='2026-01-01T00:00:01Z',
  earlierConclusion:t=>claim(t).recordedAt=entry(t,'a2').recordedAt,
  afterSnapshot:t=>claim(t).recordedAt='2027-01-01T00:00:00Z',
  emptyPremises:t=>claim(t).inputs=need(t).inputs=[],
  missingPremise:t=>claim(t).inputs.pop(),
  swappedPremise:t=>claim(t).inputs[0].entryId=id('o1-0'),
  swappedVisit:t=>need(t).inputs[0].visitId=id('v2'),
  duplicatePremise:t=>claim(t).inputs[0]=claim(t).inputs[1],
  duplicateRequirement:t=>need(t).inputs[0]=need(t).inputs[1],
  wrongRole:t=>claim(t).inputs[0].role='contradicts',
  wrongAssessmentOutcome:t=>need(t).inputs[1].expectedOutcome='no',
  missingExhibit:t=>delete entry(t,'r1-0').metadata.exhibitId,
  absentExhibitPlan:t=>delete need(t).inputs[0].exhibitIds,
  duplicateExhibitPlan:t=>need(t).inputs[0].exhibitIds.push('E1'),
  swappedExhibits:t=>{entry(t,'r1-0').metadata.exhibitId='E2';entry(t,'r2-0').metadata.exhibitId='E1'},
  unboundIndependent:t=>need(t).independent=[['E2','E3']],
  repeatedIndependent:t=>need(t).independent=[['E1','E1']],
  copiedMaterial:t=>entry(t,'r2-0').metadata.materialId=entry(t,'r1-0').metadata.materialId,
  copiedLocator:t=>entry(t,'r2-0').locator=entry(t,'r1-0').locator='urn:source:same',
  copiedDigest:t=>entry(t,'r2-0').integrity=entry(t,'r1-0').integrity={algorithm:'sha256',digest:'f'.repeat(64),coveredMaterial:'fixture'},
  withdrawnPremise:t=>t.record.entries.push({id:id('review'),type:'Decision',recordedAt:t.record.recordedAt,
    attribution:{actorId:id('actor')},targetInvestigationId:t.record.investigationId,
    disposition:'withdrawn',reviewedEntryIds:[id('a1')],selectedInputIds:[id('a1')],
    rationale:'Synthetic withdrawal',policyStatus:{status:'notApplicable'},authorityStatus:{status:'notApplicable'}}),
})){
  test('intact route still requires review for '+name,async()=>{
    const t=fixture();
    change(t);
    await exchange(t);
    const rejected=checkClaim(t);
    assert.equal(rejected.status,'review');
    assert.ok(rejected.reasons.length);
  });
}

for(const [name,change] of Object.entries({
  partialExchange:t=>t.record.completeness.exchangeScope='partial',
  duplicateEntry:t=>t.record.entries.push(entry(t,'r1-0')),
  wrongObservationVisit:t=>entry(t,'o1-0').metadata.examinedFor=id('v2'),
  wrongObservationTime:t=>entry(t,'o1-0').eventTime.start='2026-01-01T00:01:00Z',
  contraryObservation:t=>entry(t,'a1').inputs[0].role='contradicts',
  contextOnly:t=>entry(t,'a1').inputs[0].role='context',
  sameFamily:t=>entry(t,'r2-0').metadata.sourceFamily=entry(t,'r1-0').metadata.sourceFamily,
  sameRecord:t=>entry(t,'r2-0').metadata.recordId=entry(t,'r1-0').metadata.recordId,
  ...Object.fromEntries(['v1','a1','o1-0','r1-0'].map(k=>['superseded '+k,t=>{
    t.record.entries.push({...entry(t,k),id:id('revision'),supersedes:{entryId:id(k),reason:'Correction'}});
  }]))
}))test('reject '+name,()=>{
  const t=fixture();
  change(t);
  assert.equal(checkClaim(t).status,'review');
});
