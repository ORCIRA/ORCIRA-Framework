import test from 'node:test';
import assert from 'node:assert/strict';
import {pair,correct,note,pins} from '../../v12/trial/revision-fixtures.mjs';
import {source} from '../../v12/trial/examples.mjs';
import {reviewRevision as frozen} from '../../v12/revisions.mjs';
import {reviewRevision} from './revision-profile.mjs';
import {commitment} from '../../v12/findings.mjs';

function sample(join){
  const before=pair(join);
  before.manifest.events.push(source('unrelated'));
  return [before,correct(before,['unrelated'])];
}
function revise(b,field='entityKey',value='urn:entity:corrected'){
  const input=b.record.entries.find(e=>e.id===b.report[0].assessmentId);
  input.metadata.result.facts.rows[1][field]=value;
  b.plan.visits[input.targetInstanceId].result=structuredClone(input.metadata.result);
}
async function compare(a,b,expected) {
  const notes=expected.map(i=>note(a.report[i]));
  const prior=commitment(a),after=commitment(b);
  const result=await reviewRevision(a,b,notes,pins(a,b));
  assert.equal(result.status,'linked',result.reasons.join(' '));
  assert.deepEqual(result.reassessed.map(x=>x.key),notes.map(n=>n.key));
  assert.equal(result.unaffected.length,2-notes.length);
  for(const r of result.reassessed){
    assert.equal(r.retainedAnswer,true);
    assert.notEqual(r.priorBasis,r.currentBasis);
    for(const hash of [r.priorBasis,r.currentBasis])assert.match(hash,/^[a-f0-9]{64}$/);
  }
  for(const n of notes){
    const out=await reviewRevision(a,b,notes.filter(v=>v!==n),pins(a,b));
    assert.equal(out.status,'review');assert.match(out.reasons[0],/affected finding/);
  }
  assert.deepEqual([commitment(a),commitment(b)],[prior,after]);
}
for(const join of [false,true]){
  const expected=join?[0,1]:[0];
  const shape=join?'dependent':'parallel';
  test(shape+' control reproduces the missed change under unchanged verdict, sources and IDs',async()=>{
    const [a,b]=sample(join);revise(b);
    const out=await frozen(a,b,[],pins(a,b));
    assert.equal(out.status,'linked');
    assert.equal(out.unaffected.length,2);
    assert.deepEqual(out.reassessed,[]);
    const annotated=await frozen(a,b,expected.map(i=>note(a.report[i])),pins(a,b));
    assert.equal(annotated.status,'review');
    assert.match(annotated.reasons[0],/Unexpected reassessment/);
    await compare(a,b,expected);
  });
  test(shape+' handles two consecutive interpretations of the same records',async()=>{
    const [a,b]=sample(join);revise(b);
    const c=correct(b,['unrelated-new']);
    revise(c,'observedAt','2026-01-01T00:08:00Z');
    await compare(a,b,expected);await compare(b,c,expected);
  });
  test(shape+' preserves direct and indirect source withdrawal behavior',async()=>{
    const a=pair(join),b=correct(a,['E0']),c=correct(b,['E0-new']);
    await compare(a,b,expected);await compare(b,c,expected);
    await compare(a,correct(a,['E1']),[1]);await compare(a,correct(a,['E0','E1']),[0,1]);
  });
  test(shape+' ignores unrelated changes and dictionary order',async()=>{
    const [a,b]=sample(join);
    b.record.entries=b.record.entries.map(e=>Object.fromEntries(Object.entries(e).reverse()));
    await compare(a,b,[]);
    const result=await reviewRevision(a,b,[note(a.report[0])],pins(a,b));
    assert.match(result.reasons[0],/Unexpected reassessment/);
  });
  for(const [what,edit] of [
    ['observation',b=>{b.record.entries.find(e=>e.type==='Observation').statement='The roster was interpreted at the beginning of the interval.'}],
    ['rationale',b=>{b.record.entries.find(e=>e.type==='Assessment').rationale='Assessment covers the bounded roster only.'}],
    ['evidence description',b=>{b.record.entries.find(e=>e.type==='EvidenceReference').description='Roster scoped to the current interval.'}]
  ])test(shape+' recognizes '+what+' differences',async()=>{
    const [a,b]=sample(join);edit(b);await compare(a,b,expected);
  });
  test(shape+' a revised report explanation is local to that claim',async()=>{
    const [a,b]=sample(join);
    b.report[0].reason='The result depends on the unique member criterion in this interval.';
    await compare(a,b,[0]);
  });
}
test('does not legitimize a bad source, invalid prior commitment, unscoped note or duplicate',async()=>{
  const [a,b]=sample(false);revise(b);
  const n=note(a.report[0]),p=pins(a,b);
  for(const notes of [[n,n],[{...n,reason:' '}],[{...n,current:'other'}],[{...n,prior:'other'}]]){
    assert.equal((await reviewRevision(a,b,notes,p)).status,'review');
  }
  const stale=correct(a,['E0']);
  stale.record=a.record;stale.plan=a.plan;
  assert.equal((await reviewRevision(a,stale,[n],pins(a,stale))).status,'review');
  const wrong=structuredClone(a);wrong.report[0].reason='Different snapshot';
  assert.match((await reviewRevision(wrong,b,[n],p)).reasons[0],/Previous snapshot/);
});
