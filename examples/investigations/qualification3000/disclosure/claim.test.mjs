// Synthetic evidence. No case text or identifiers.
import test from 'node:test';
import assert from 'node:assert/strict';
import {verifyFacts} from '../../v15/evidence.mjs';

const window={status:'bounded',start:'2026-01-01T00:00:00Z',end:'2026-01-02T00:00:00Z'};
const scope={subject:'urn:population:one',itemId:'urn:report:one',revisionId:'urn:version:one',
  claimId:'urn:claim:possible-access',contextId:'urn:context:original'};
const reading={bindings:scope,at:window.start,exhibitId:'E',status:'explicit',form:'text',region:'summary',
  reading:'The records were available to an unintended audience.'};
const refs=[{metadata:{exhibitId:'E',statement:structuredClone(reading)}}];
const accepts=(v,b=scope,f=reading,s=refs)=>verifyFacts('statement',v,b,window,f,s);

test('Access possibility cannot be carried over to a different claim, group or revision',()=>{
  assert.ok(accepts('yes'));
  for(const partial of [{claimId:'urn:claim:confirmed-reading'},{subject:'urn:population:all'},
    {revisionId:'urn:version:two'},{contextId:'urn:context:another'}]){
    const updated={...scope,...partial};
    assert.equal(accepts('yes',updated),false);
    assert.equal(accepts('yes',updated,{...reading,bindings:updated}),false);
  }
});
test('Withdrawal retires even a previously accurate statement',()=>{
  assert.ok(accepts('yes'));
  assert.equal(accepts('yes',scope,reading,[]),false);
});
test('Counterexample: a matching pair of mislabeled attestations still needs semantic review',()=>{
  const stronger={...scope,claimId:'urn:claim:confirmed-reading'};
  const mislabeled={...reading,bindings:stronger};
  const matching=[{metadata:{exhibitId:'E',statement:structuredClone(mislabeled)}}];
  // This is only the structural receiver's answer. Reading still describes possibility.
  assert.equal(accepts('yes',stronger,mislabeled,matching),true);
  assert.equal(mislabeled.reading,reading.reading);
});

import {exampleFacts} from '../../v9/observation-examples.mjs';
const personScope={subject:'urn:person:a',personId:'urn:person:a',objectId:'urn:postcard:unit',
  revisionId:'urn:edition:one',activityId:'urn:activity:personal-view',unitKind:'urn:unit:panel',thresholdId:'urn:orcira:count:1'};
const witness=[{metadata:{exhibitId:'obs-1'}}];
const testView=(answer,subject,facts)=>verifyFacts('threshold',answer,subject,window,facts,witness);
test('A named person and revision support a one-item viewing test, without transferring to another person',()=>{
  const visit=exampleFacts('threshold','yes',personScope,window,witness);
  assert.ok(testView('yes',personScope,visit));
  assert.equal(testView('yes',{...personScope,personId:'urn:person:b'},visit),false);
  assert.equal(testView('yes',{...personScope,revisionId:'urn:edition:two'},visit),false);
  assert.equal(testView('yes',{...personScope,personId:undefined},visit),false);
  visit.items[0].kind='display';
  assert.equal(testView('yes',personScope,visit),false);
});
test('A limited observation without a confirmed view cannot exclude reading',()=>{
  const negative=exampleFacts('threshold','no',personScope,window,witness);
  assert.ok(testView('no',personScope,negative));
  negative.coverage.complete=false;
  assert.equal(testView('no',personScope,negative),false);
  assert.equal(testView('yes',personScope,negative),false);
  assert.ok(testView('unknown',personScope,{status:'unresolved'}));
});

import {exampleMeasure} from '../../v11/measures.mjs';
// The population must be established outside the arithmetic. A qualifying
// reader is a person proven to have viewed this content outside the permitted group.
const zero={subject:'urn:revision:one',populationId:'urn:population:outside-readers',
  entityKind:'urn:entity-kind:person',identityRule:'urn:identity:episode',countClaim:'urn:orcira:count:0'};
const zeroReaders=(answer,values)=>verifyFacts('entity-count',answer,zero,window,values,witness);
test('One verified reader refutes zero even when other readers are unknown',()=>{
  const one=exampleMeasure('entity-count','no',zero,window,witness);
  one.coverage.complete=false;
  assert.ok(zeroReaders('no',one));
  assert.equal(zeroReaders('yes',one),false);
  one.rows[0].stable=false;
  one.rows[0].entityKey=null;
  assert.equal(zeroReaders('no',one),false);
  assert.equal(zeroReaders('yes',one),false);
  assert.ok(zeroReaders('unknown',{status:'unresolved'}));
});
test('An empty list without complete coverage cannot establish zero outside readers',()=>{
  const none=exampleMeasure('entity-count','yes',zero,window,witness);
  assert.ok(zeroReaders('yes',none));
  none.coverage.complete=false;
  assert.equal(zeroReaders('yes',none),false);
  assert.equal(zeroReaders('no',none),false);
  assert.ok(zeroReaders('unknown',{status:'unresolved'}));
});
