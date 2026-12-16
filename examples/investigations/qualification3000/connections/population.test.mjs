// A change of audience invalidates the original population binding. Use synthetic
// receipts here, never the restricted case exhibits or hidden reference answers.
import test from 'node:test';
import assert from 'node:assert/strict';
import {verifyFacts} from '../../v15/evidence.mjs';
import {exampleAggregate} from '../../v10/totals.mjs';

const window = {status:'bounded',start:'2026-03-01T01:00:00Z',end:'2026-03-01T02:00:00Z'};
const original = {subject:'urn:topic:notice', populationId:'urn:audience:initial',criterionId:'urn:criterion:delivery'};
const revised = {...original,populationId:'urn:audience:revised'};
const records = [{metadata:{exhibitId:'record-A'}}];
const sample = (answer,scope=original) => exampleAggregate('all-members',answer,scope,window,records);
const accepts = (answer,facts,scope=original) => verifyFacts('all-members',answer,scope,window,facts,records);

test('A counterexample from the later audience cannot disprove delivery to the earlier audience',()=>{
  const later=sample('no',revised);
  assert.equal(accepts('no',later),false);
  assert.equal(accepts('no',later,revised),true);
  const early=sample('no');
  early.members=later.members;
  assert.equal(accepts('no',early),false);
});

test('If the population was never established, neither definite answer is supported',()=>{
  const empty=sample('yes');
  empty.members=[];
  empty.coverage.memberCount=0;
  assert.equal(accepts('yes',empty),false);
  assert.equal(accepts('no',empty),false);
  assert.equal(accepts('unknown',sample('unknown')),true);
});

test('Incomplete coverage can still establish one actual missed member',()=>{
  const early=sample('no');
  assert.equal(early.coverage.complete,false);
  assert.equal(accepts('no',early),true);
  early.members[0].qualifies=null;
  assert.equal(accepts('no',early),false);
});

test('A complete, nonempty roster with every member accounted for can support yes',()=>{
  const early=sample('yes');
  assert.equal(accepts('yes',early),true);
  early.coverage.complete=false;
  assert.equal(accepts('yes',early),false);
});
