import test from 'node:test';
import assert from 'node:assert/strict';
import {reviewRevision} from './revisions.mjs';
import {pair,correct,note,pins} from './trial/revision-fixtures.mjs';

test('same verdict needs a new check through two successive corrections',async()=>{
  const d=pair(true);
  const b=correct(d,['E0']),c=correct(b,['E0-new']);
  for(const [previous,current] of [[d,b],[b,c]]){
    const expected=pins(previous,current),notes=previous.report.map(note);
    const ok=await reviewRevision(previous,current,notes,expected);
    assert.equal(ok.status,'linked',ok.reasons.join(' '));
    assert.equal(ok.reassessed.length,2);
    assert(ok.reassessed.every(x=>x.retainedAnswer));
    for(const missing of [0,1]){
      const r=await reviewRevision(previous,current,[notes[missing]],expected);
      assert.match(r.reasons[0],/unchanged answer/);
    }
    const stale={...previous,manifest:current.manifest};
    assert.equal((await reviewRevision(previous,stale,notes,expected)).status,'review');
  }
});

test('a route alone does not propagate withdrawal, an explicit joined input does',async()=>{
  for(const join of [true,false]){
    for(const ids of [['E0'],['E1'],['E0','E1']]){
      const previous=pair(join),current=correct(previous,ids);
      const expected=pins(previous,current);
      const notes=previous.report.filter((f,i)=>ids.includes('E'+i)||(join&&i===1)).map(note);
      const r=await reviewRevision(previous,current,notes,expected);
      assert.equal(r.status,'linked',r.reasons.join(' '));
      assert.equal(r.reassessed.length,notes.length);
      assert.equal(r.unaffected.length,2-notes.length);
      assert.equal((await reviewRevision(previous,current,notes.slice(1),expected)).status,'review');
    }
  }
});

test('reject rewritten history, invented reassessments and substituted snapshots',async()=>{
  const a=pair(false),b=correct(a,['E1']);
  const expected=pins(a,b),notes=[note(a.report[1])];
  assert.equal((await reviewRevision(a,b,a.report.map(note),expected)).status,'review');
  const tampered=structuredClone(a);
  tampered.report[0].reason='different';
  assert.match((await reviewRevision(tampered,b,notes,expected)).reasons[0],/Previous snapshot/);
  b.manifest.events[2].reason='Changed after the fact';
  assert.match((await reviewRevision(a,b,notes,pins(a,b))).reasons[0],/complete earlier/);
});
