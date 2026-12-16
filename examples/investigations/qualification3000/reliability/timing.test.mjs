// A deliberately synthetic two-component event. No historical source is embedded.
import test from 'node:test';
import assert from 'node:assert/strict';
import {verifyFacts} from '../../v15/evidence.mjs';
import {exampleFacts} from '../../v9/observation-examples.mjs';

const scope={subject:'urn:case:one',leftId:'urn:event:primary',rightId:'urn:event:secondary'};
const window={status:'bounded',start:'2026-01-02T10:00:00Z',end:'2026-01-02T12:00:00Z'};
const evidence=[{metadata:{exhibitId:'obs-1'}}];
const check=(v,f)=>verifyFacts('order',v,scope,window,f,evidence);
function pair(){
  const obs=exampleFacts('order','yes',scope,window,evidence);
  obs.left.max='2026-01-02T11:00:00Z';
  obs.right.min=window.start;
  return obs;
}
test('Two upper bounds do not establish which component recovered first',()=>{
  const facts=pair();
  assert.equal(check('yes',facts),false);
  assert.equal(check('no',facts),false);
  assert.equal(check('unknown',{status:'unresolved'}),true);
});
test('A shared boundary can allow a tie, whereas separated bounds prove precedence',()=>{
  const facts=pair();
  facts.right.min=facts.left.max;
  assert.equal(check('yes',facts),false);
  facts.right.min='2026-01-02T11:00:01Z';
  assert.equal(check('yes',facts),true);
  assert.equal(check('no',facts),false);
});
test('A third component cannot supply the second recovery time',()=>{
  const facts=pair();facts.right.min=window.end;
  assert.ok(check('yes',facts));
  facts.right.eventId='urn:event:unrelated';
  assert.equal(check('yes',facts),false);
});
