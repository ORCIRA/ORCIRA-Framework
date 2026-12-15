// Check actual exported records, not an author's planned path.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,readdirSync} from 'node:fs';
import {join} from 'node:path';
import {validateBundle} from '../../../core/v0.1.0-draft.1/index.mjs';
import {checkComposition} from '../v2/composition.mjs';
import {checkInvestigation} from './routing.mjs';

const [file,folder,level]=process.argv.slice(2);
const content=readFileSync(file,'utf8'), graph=JSON.parse(content);
const pin=createHash('sha256').update(content).digest('hex');
const read=path=>JSON.parse(readFileSync(path,'utf8'));
const original=level==='original';
assert(original || level==='level2');
const expected=Array.from({length:original?20:100},(_,i)=>original?String(i+1).padStart(2,'0'):'level-'+String(i+1).padStart(3,'0'));
assert.deepEqual(readdirSync(folder).filter(f=>f.endsWith('.record.json')).sort(),expected.map(id=>id+'.record.json'));
const traces=original?null:read(join(folder,'../traces.json'));
const results=[];
for (const [index,id] of expected.entries()) {
  const name=id+'.record.json';
  const record=read(join(folder,name));
  assert.equal(record.metadata.caseId,id);
  assert.deepEqual(record.definitionReferences.map(d=>d.sha256),[pin]);
  assert.deepEqual(record.dependencies,[]);
  const bundle={format:'tensor-investigation-bundle',bindingVersion:graph.contractRef.bindingVersion,record,
    definitions:[{path:'core.definition.json',content}]};
  assert.equal((await validateBundle(bundle)).status,'pass',id);
  checkComposition(bundle);
  const review=checkInvestigation(graph,record);
  assert.equal(review.status,'pass',id+' '+JSON.stringify(review.reasons));
  const rows=record.entries, visits=rows.filter(r=>r.type==='QuestionInstance');
  const findings=rows.filter(r=>r.type==='Assessment');
  const choices=rows.filter(r=>r.type==='Decision');
  assert.equal(review.open.length,findings.filter(r=>r.outcome==='unknown').length);
  if (original) {
    const old=read(new URL('../v4/shared/'+name,import.meta.url));
    // Only the pin, its namespace and newly required evidence link may change.
    const stable=r=>JSON.parse(JSON.stringify(r.entries,(k,v)=>
      k==='definitionRef'||k==='examinedFor'?undefined:
      k==='metadata'&&Object.keys(v).every(x=>x==='examinedFor')?undefined:v)
      .replaceAll(r.definitionReferences[0].sha256,'CORE'));
    assert.deepEqual(stable(record),stable(old),id+' changed');
  } else {
    const trace=traces[index];
    assert.equal(trace.id,id);
    assert.equal(visits.length,trace.steps.length);
    for (const [i,s] of trace.steps.entries()) {
      const q=visits[i];
      assert.equal(q.questionId,'urn:orcira:core:'+s.q);
      assert.equal(findings[i].outcome,s.answer);
      assert.equal(q.origin.originDecisionId,s.from?choices[s.from-1].id:undefined);
      assert.equal(findings[i].rationale,s.evidence);
    }
    assert.equal(visits.at(-1).origin.kind,'entry');
    assert.equal(visits.at(-1).questionId,'urn:orcira:core:handoff');
  }
  // Both the handoff reasoning and the decision inventory are independently mandatory.
  for (const field of ['inputs','selectedInputIds']) {
    const damaged=structuredClone(record);
    const lead=findings.find(r=>r.outcome==='unknown')??findings[0];
    const target=field==='inputs'?findings.at(-1):choices.at(-1);
    const row=damaged.entries.find(e=>e.id===target.id);
    row[field]=row[field].filter(i=>(i.entryId??i)!==lead.id);
    const issue=(field==='inputs'?'missing-handoff-input ':'missing-decision-input ')+lead.id;
    assert(checkInvestigation(graph,damaged).reasons.includes(issue),id);
  }
  results.push({id,visits:visits.length,open:review.open.length,inventory:'pass',omissionsRejected:2});
}
if(original) {
  for (const [kind,status] of [['pending','review'],['reviewed','pass']]) {
    const r=read(join(folder,'../late-'+kind+'.record.json'));
    const check=checkInvestigation(graph,r);
    assert.equal(check.status,status,JSON.stringify(check.reasons));
    assert.equal(check.stale.length,kind==='pending'?4:0);
  }
}
console.log(JSON.stringify({version:graph.version,sha256:pin,results},null,2));
