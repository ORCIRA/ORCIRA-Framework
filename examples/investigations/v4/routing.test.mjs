// Small projections of records already checked by the exchange binding.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { checkRoutes } from './routing.mjs';

const pin = { id:'urn:core', version:'test' };
const time = {status:'bounded', start:'2026-01-01T00:00:00Z', end:'2026-01-01T00:30:00Z'};
const parameters = {
  principal:{required:true, bindsTo:'subject:principal'},
  window:{required:true, bindsTo:'timeContext'},
};
const question = (id, rule, resumePrerequisites) => ({id, parameters,
  metadata:{domain:'Identity', source:{references:[{rule}]}, resumePrerequisites}});
const definition = {
  ...pin, entryQuestionIds:['match','resume','retain'],
  questions:[question('match','primary-match'), question('validation','primary-validation'),
    question('resume','restored-hypothesis',['matching-record','validated-event']),
    question('retain','restored-retention',['retained-assessment-record'])],
  transitions:[{id:'lead', sourceQuestionId:'match', targetQuestionId:'validation', guardOutcome:'yes'}],
};
function history() {
  const entries = [];
  function visit(n, questionId, resume) {
    const subjectBindings = {principal:'urn:principal:alpha'};
    entries.push(
      {id:'q'+n, type:'QuestionInstance', definitionRef:pin, questionId, subjectBindings,
        parameterBindings:{...subjectBindings,window:time}, timeContext:time, metadata:{resume},
        origin:n===2 ? {kind:'transition',originDecisionId:'d1'} : {kind:'entry'}},
      {id:'r'+n,type:'EvidenceReference',description:'Material '+n},
      {id:'o'+n,type:'Observation',statement:'Observation '+n,method:'Inspect',evidenceRefIds:['r'+n]},
      {id:'a'+n,type:'Assessment',targetInstanceId:'q'+n,outcome:'yes',applicability:{status:'applicable'},
        inputs:[{entryId:'o'+n,role:'supports'}]},
    );
  }
  visit(1,'match');
  entries.push({id:'d1',type:'Decision',targetInstanceId:'q1',selectedAssessmentId:'a1',
    disposition:'transition',selections:[{transitionId:'lead',targetInstanceId:'q2'}]});
  visit(2,'validation');
  visit(3,'resume',{'matching-record':['a1'],'validated-event':['a2']});
  visit(4,'retain',{'retained-assessment-record':['a3']});
  visit(5,'match');
  entries.forEach((e,i) => { e.recordedAt=new Date(Date.UTC(2026,0,1,1,0,i)).toISOString(); });
  return {entries};
}
test('allows a fresh lead, scoped resumptions and new evidence without mutating the record', () => {
  const record = history(), before = structuredClone(record);
  assert.deepEqual(checkRoutes(definition,record),{status:'pass',reasons:[]});
  assert.deepEqual(record,before);
});
const challenges = [
  ['missing proof', r=>delete r.q3.metadata.resume, /resume proof/],
  ['wrong role', r=>r.q3.metadata.resume['validated-event']=['a1'], /validated-event/],
  ['future proof', r=>r.q4.metadata.resume['retained-assessment-record']=['a5'], /retained-assessment/],
  ['other subject', r=>r.q3.subjectBindings.principal=r.q3.parameterBindings.principal='urn:beta', /resume proof/],
  ['other interval', r=>r.q3.parameterBindings.window=r.q3.timeContext={...time,end:'2026-01-01T01:00:00Z'}, /resume proof/],
  ['missing binding', r=>delete r.q1.parameterBindings.principal, /unbound subject/],
  ['missing evidence', r=>r.a3.inputs=[{entryId:'a1',role:'context'}], /missing direct/],
  ['different source', r=>r.d1.targetInstanceId='q2', /source assessment/],
  ['different guard', r=>r.a1.outcome='no', /guard/],
  ['different target', r=>r.q2.questionId='match', /mismatched target/],
  ['different origin', r=>r.q2.origin.originDecisionId='d2', /originating decision/],
  ['reused target', r=>r.d1.selections[0].targetInstanceId='q1', /must be fresh/],
  ['entry bypass', r=>r.q2.origin={kind:'entry'}, /designated entry/],
  ['copy with new IDs', r=>r.r5.description='  Material  1 ', /new evidence/],
  ['same digest', r=>r.r5.integrity=r.r1.integrity={algorithm:'sha256',digest:'a'.repeat(64)}, /new evidence/],
];
for (const [title, change, pattern] of challenges) test(title, () => {
  const record = history();
  change(Object.fromEntries(record.entries.map(e=>[e.id,e])));
  const result = checkRoutes(definition, record);
  assert.equal(result.status,'review');
  assert.match(result.reasons.join('\n'), pattern);
});
