// Development counterexample only. No change to either assigned graph or grade.
import test from 'node:test';
import assert from 'node:assert/strict';
import {verifyFacts} from '../../v17/evidence.mjs';
import {instant} from '../../v8/evidence.mjs';
import {exampleFacts} from '../../v9/observation-examples.mjs';

const w={start:'2026-06-07T12:00:00Z',end:'2026-06-07T13:00:00Z',status:'bounded'};
const b={subject:'urn:case:demo',leftId:'urn:sample:first',rightId:'urn:sample:second'};
const refs=[{metadata:{exhibitId:'demo'}}];
const stamp=seconds=>new Date(instant(w.start)+seconds*1000).toISOString();
function events(lo,hi,min,max){
  const e=exampleFacts('order','yes',b,w,refs);
  e.left.min=stamp(lo);e.left.max=stamp(hi);
  e.right.min=stamp(min);e.right.max=stamp(max);
  return e;
}
// Limit to two distinct, independently bounded observations with proved precedence.
// A shared clock error could narrow this range, which needs its own evidence.
function elapsedRange(e){
  if(!verifyFacts('order','yes',b,w,e,refs))return null;
  return [instant(e.right.min)-instant(e.left.max),instant(e.right.max)-instant(e.left.min)];
}
test('Identical order answers can imply different or imprecise durations',()=>{
  assert.deepEqual(elapsedRange(events(0,0,30,30)),[30000,30000]);
  assert.deepEqual(elapsedRange(events(0,0,45,45)),[45000,45000]);
  assert.deepEqual(elapsedRange(events(0,10,30,45)),[20000,45000]);
});
test('No duration from missing offsets, a different event, an uncited observation or unresolved order',()=>{
  for(const change of [
    e=>e.right.max='2026-06-07T12:01:00',
    e=>e.left.eventId='urn:sample:other',
    e=>e.right.exhibitIds=[],
    e=>e.left.max=stamp(30)
  ]){
    const e=events(0,10,30,45);
    change(e);
    assert.equal(elapsedRange(e),null);
  }
  const offset=events(0,0,30,30);
  offset.right.min=offset.right.max='2026-06-07T08:00:30-04:00';
  assert.deepEqual(elapsedRange(offset),[30000,30000]);
});
test('Both extrema match every pair of admissible integer clock readings on a 10-second grid',()=>{
  let checked=0;
  for(let l=0;l<=9;l++)for(let h=l;h<=9;h++)
    for(let a=h+1;a<=9;a++)for(let z=a;z<=9;z++){
      const values=[];
      for(let i=l;i<=h;i++)for(let j=a;j<=z;j++)values.push(1000*(j-i));
      assert.deepEqual(elapsedRange(events(l,h,a,z)),[Math.min(...values),Math.max(...values)]);
      checked++;
    }
  assert.equal(checked,495);
});
