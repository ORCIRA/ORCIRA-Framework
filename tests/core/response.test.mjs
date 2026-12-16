import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { replayResponses } from '../../examples/investigations/v2/response.mjs';

function sample(id) {
  const read = suffix => JSON.parse(readFileSync(new URL('../../examples/investigations/v2/'+id+'.'+suffix+'.json',import.meta.url)));
  const {record} = read('bundle'), definition = read('definition'), pack = read('layers');
  const [vendor,business] = pack.layers;
  const at = n => record.metadata.walkthrough.frames[n-1].through;
  const run = options => replayResponses(record,definition,pack,options);
  return {record,definition,pack,vendor,business,at,run};
}
const rules = result => result.matches.map(m=>m.ruleId);
const keys = result => result.matches.flatMap(m=>m.actions.map(a=>a.key));

for (const id of ['soc-signin','workload-cloud-egress','parallel-followup','attachment-host-tool','cloud-review']) {
  test(id+' replays deterministically and neither layer controls Core',()=>{
    const {record,pack,vendor,business,run} = sample(id);
    const original = structuredClone(record);
    const both = run();
    assert.deepEqual(run(),both);
    assert.ok(both.matches.length);
    assert.equal(new Set(keys(both)).size,keys(both).length);
    assert.ok(both.matches.every(m=>m.actions.every(a=>a.method)));
    pack.layers = [business];
    assert.deepEqual(keys(run()),keys(both));
    assert.ok(run().matches.every(m=>m.actions.every(a=>!a.method)));
    pack.layers = [vendor];
    assert.deepEqual(rules(run()),[]);
    pack.layers = [];
    assert.deepEqual(rules(run()),[]);
    assert.deepEqual(record,original);
  });
}

test('entry uses recorded lead creation, not frame order. One No proposes independent tasks',()=>{
  const {run,at,record} = sample('soc-signin');
  assert.deepEqual(rules(run({through:at(3)})),[]);
  const result = run({through:at(4)});
  assert.deepEqual(rules(result),['missing-approval','plan-opened']);
  assert.deepEqual(result.matches[0].actions.map(a=>a.kind),['notify','draft','convene']);
  assert.equal(result.matches[0].actions[1].approvalBy,'Communications lead');
  assert.equal(result.matches[1].inputIds[0],record.entries[at(4)-1].id);
  assert.deepEqual(keys(result),keys(run()));
  assert.equal(result.simulation,true);
  for (const answer of ['unknown','yes']) {
    // Predicate-level counterfactual. Stop before the historical decision for No.
    const i = record.entries.findIndex(e=>e.id===result.matches[0].inputIds[0]);
    record.entries[i].outcome=answer;
    assert.deepEqual(rules(run({through:i+1})),[]);
  }
});

test('business and tool changes are independent and preserve the original investigation',()=>{
  const {record,run,business,vendor} = sample('soc-signin');
  const original = structuredClone(record), initial = run();
  vendor.methods.notify = 'Team inbox';
  vendor.version = '3.0.0';
  assert.deepEqual(keys(run()),keys(initial));
  assert.equal(run().matches[0].actions[0].method,'Team inbox');
  business.owner='Another SOC';
  business.version='1.0.0';
  business.rules=business.rules.slice(0,1);
  business.rules[0].actions=business.rules[0].actions.slice(0,1);
  business.rules[0].actions[0].task='Message the shift lead';
  assert.equal(keys(run()).length,1);
  assert.ok(!keys(initial).includes(keys(run())[0]));
  assert.deepEqual(record,original);
});

test('time uses an explicit cutoff, does not assume production, respects corrections at the deadline',()=>{
  const {record,run,at} = sample('cloud-review');
  const {pending:[timer]} = run();
  assert.deepEqual(rules(run({through:at(2)})),['recorded-change']);
  assert.deepEqual(rules(run({asOf:new Date(Date.parse(timer.dueAt)-1).toISOString()})),['recorded-change','classify']);
  assert.deepEqual(rules(run({asOf:timer.dueAt})),['recorded-change','classify','classification-overdue']);
  const previous = record.entries.find(e=>e.id===timer.inputId);
  record.entries.push({...previous,id:'correction',outcome:'yes',recordedAt:timer.dueAt,supersedes:{entryId:previous.id}});
  assert.deepEqual(rules(run()),['recorded-change','classify','production-review']);
  assert.equal(run().matches[1].status,'review');
  assert.deepEqual(run().pending,[]);
  record.entries.at(-1).recordedAt=new Date(Date.parse(timer.dueAt)+1).toISOString();
  assert.deepEqual(run().matches.map(m=>m.status),['proposed','review','review','proposed']);
});

test('revisions flag earlier proposals and create distinct findings, without assuming delivery',()=>{
  const {run,at} = sample('attachment-host-tool');
  const before=run({through:at(5)}),after=run({through:at(6)});
  assert.deepEqual(rules(before),['missing-content']);
  assert.deepEqual(rules(after),['missing-content','restricted-request','content-corrected']);
  assert.equal(before.matches[0].status,'proposed');
  assert.equal(after.matches[0].status,'review');
  assert.equal(after.matches[0].reviewEventId,after.matches[1].inputIds[0]);
  assert.deepEqual(after.matches[2].inputIds,[after.matches[1].inputIds[0],before.matches[0].inputIds[0]]);
  assert.equal(after.matches[1].actions[0].kind,'severity');
});

test('context requires a sourced fact on the exact occurrence, even on a repeat visit',()=>{
  const {record,run} = sample('parallel-followup');
  const instanceId = record.entries.find(e=>e.type==='QuestionInstance').id;
  const fact = {instanceId,key:'account-class',value:'executive',source:'Fictional directory'};
  assert.equal(run().skipped.length,2);
  const replay=run({facts:[fact]});
  assert.equal(replay.matches.filter(m=>m.ruleId==='priority-identity').length,1);
  assert.equal(replay.matches[0].context.source,fact.source);
  assert.equal(run({facts:[fact,fact]}).skipped.length,2);
  assert.equal(run({facts:[{...fact,source:''}]}).skipped.length,2);
});

test('a compound rule needs an explicit matching input for the same object and window',()=>{
  const {record,run} = sample('workload-cloud-egress');
  const [match]=run().matches;
  assert.equal(match.ruleId,'uncovered-read');
  assert.equal(match.inputIds.length,2);
  const required=record.entries.find(e=>e.id===match.inputIds[1]);
  const target=record.entries.find(e=>e.id===required.targetInstanceId);
  target.timeContext={...target.timeContext,start:'2026-10-13T08:38:00Z'};
  assert.deepEqual(rules(run()),['workload-plan']);
  assert.equal(run().skipped[0].reason,'prerequisite');
});

test('reject drift, executable fields, unknown semantics, duplicate IDs and invalid clocks',()=>{
  for (const change of [
    ({pack})=>pack.definition.sha256='0'.repeat(64),
    ({pack})=>pack.version='3',
    ({business:b})=>b.rules[0].when.questionId='Q45',
    ({business:b})=>b.rules[0].when.outcome=false,
    ({business:b})=>b.rules[0].when.event='clicked',
    ({business:b})=>b.rules[0].when.event='constructor',
    ({business:b})=>b.rules[0].actions[0].url='https://example.org',
    ({business:b})=>b.rules[0].actions[0].authorized=true,
    ({business:b})=>b.rules[0].actions[0].mode='execute',
    ({business:b})=>b.rules[0].actions[0].kind='publish',
    ({business:b})=>b.rules[0].actions.push(b.rules[0].actions[0]),
    ({business:b})=>b.rules.push(b.rules[0]),
    ({business:b})=>b.rules[0].transitions=[],
    ({vendor:v})=>v.methods.unknown='tool',
  ]) {
    const example = sample('soc-signin');
    change(example);
    assert.throws(()=>example.run(),/Response profile/);
  }
  const {business,run} = sample('cloud-review');
  assert.throws(()=>run({through:-1}));
  assert.throws(()=>run({asOf:'invalid'}));
  assert.throws(()=>run({asOf:'2026-01-01T00:00:00.000Z'}));
  business.rules[2].when.minutes=-1;
  assert.throws(()=>run());
});
