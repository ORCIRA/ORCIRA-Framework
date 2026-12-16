// Synthetic facts only. These are tests of existing receiver behavior.
import test from 'node:test';
import assert from 'node:assert/strict';
import {verifyFacts} from '../../v15/evidence.mjs';
import {exampleFacts} from '../../v9/observation-examples.mjs';

const period={status:'bounded',start:'2026-01-01T00:00:00Z',end:'2026-01-02T00:00:00Z'};
const evidence=[{metadata:{exhibitId:'witness-one'}}];
const message={subject:'urn:person:a',personId:'urn:person:a',objectId:'urn:object:message',
  revisionId:'urn:revision:1',activityId:'urn:activity:opening',unitKind:'urn:unit:item',thresholdId:'urn:orcira:count:1'};
const file={...message,objectId:'urn:object:attachment'};
const reading={...file,activityId:'urn:activity:personal-view'};
const factFor=(scope,answer='yes')=>exampleFacts('threshold',answer,scope,period,evidence);
const check=(scope,fact,answer='yes')=>verifyFacts('threshold',answer,scope,period,fact,evidence);

test('A message opening is insufficient to prove opening its attachment',()=>{
  const fact=factFor(message);
  assert.ok(check(message,fact));
  assert.equal(check(file,fact),false);
  assert.equal(check(reading,fact),false);
  assert.ok(check(file,{status:'unresolved'},'unknown'));
});
test('Opening the file is distinct from viewing its contents',()=>{
  const fact=factFor(file);
  assert.ok(check(file,fact));
  assert.equal(check(reading,fact),false);
  assert.ok(check(reading,factFor(reading)));
});
test('No recorded attachment viewing cannot exclude it without coverage',()=>{
  const none=factFor(reading,'no');
  assert.ok(check(reading,none,'no'));
  none.coverage.complete=false;
  assert.equal(check(reading,none,'no'),false);
  assert.equal(check(reading,none,'yes'),false);
});

import {exampleAggregate} from '../../v10/totals.mjs';
const groups={subject:'urn:subject:mailing',leftSetId:'urn:set:confirmed-message-openers',
  rightSetId:'urn:set:documented-invoice-readers',identityRule:'urn:rule:person-during-mailing'};
const shares=(answer,facts)=>verifyFacts('overlap',answer,groups,period,facts,evidence);
test('One matching person proves an overlap even with partial lists',()=>{
  const facts=exampleAggregate('overlap','yes',groups,period,evidence);
  assert.ok(!facts.left.coverage.complete && !facts.right.coverage.complete);
  assert.ok(shares('yes',facts));
  assert.equal(shares('no',facts),false);
  facts.right.members[0].identityRule='urn:rule:mailbox-instead';
  assert.equal(shares('yes',facts),false);
});
test('Equal list sizes cannot prove overlap, and partial lists cannot exclude overlap',()=>{
  const facts=exampleAggregate('overlap','no',groups,period,evidence);
  assert.equal(facts.left.members.length,facts.right.members.length);
  assert.equal(shares('yes',facts),false);
  assert.ok(shares('no',facts));
  facts.right.coverage.complete=false;
  assert.equal(shares('no',facts),false);
  assert.equal(shares('yes',facts),false);
  assert.ok(shares('unknown',{status:'unresolved'}));
});
