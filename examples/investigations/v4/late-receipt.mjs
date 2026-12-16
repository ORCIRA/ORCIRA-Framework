// Counterfactual branch for the same graph and case. Never replace the historical record.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import { validateBundle } from '../../../core/v0.1.0-draft.1/index.mjs';
import { reviewRecord } from './replay.mjs';

const folder=process.argv[2];
const record=JSON.parse(readFileSync(join(folder,'records','16.record.json')));
const content=readFileSync(join(folder,'records','core.definition.json'),'utf8');
const entry=key=>record.entries.find(e=>e.id.endsWith(':'+key));
const key=id=>id.split(':').at(-1);
const bundle={format:'tensor-investigation-bundle',bindingVersion:record.contractRef.bindingVersion,
  record,definitions:[{path:'core.definition.json',content}]};
const start=entry('observation-16');
const scope=start.metadata.accounting;
const late=JSON.parse(readFileSync(join(folder,'late-inventory.json')));
assert.equal(scope.counts.yes,1);
assert.equal(late.counts.yes,2);
const diffs=late.rows.filter((r,i)=>JSON.stringify(r)!==JSON.stringify(scope.rows[i]));
assert.deepEqual(diffs.map(r=>r.member),['B16 ordinal 002']);
const next=()=>new Date(Date.parse(record.recordedAt)+1000).toISOString();
const id=key=>'urn:orcira:counterfactual:16:'+key;
function append(e) {
  e.recordedAt=next();
  record.entries.push(e);
  record.recordedAt=e.recordedAt;
}
// The source manifest changed. Preserve the earlier observation and its original
// evidence identity. Record a fresh observation of the revised manifest.
append({...entry('evidence-16'),id:id('revised-manifest'),
  supersedes:{entryId:entry('evidence-16').id,reason:'Second receipt added to the same bounded source manifest.'},
  description:'Test revision of the B16 manifest with an independently verified receipt for ordinal 002.'});
append({...start,id:id('late-observation'),statement:'A second receipt supports two copies. The other 238 destinations remain unknown.',
  metadata:{accounting:late},evidenceRefIds:[id('revised-manifest')]});
function expect(result,status){
  assert.equal(result.status,status,JSON.stringify(result.checks.filter(c=>c.status==='fail').slice(0,3)));
}
expect(await validateBundle(bundle),'pass');
const historical=reviewRecord(record);
assert.equal(historical.historical,'pass');
record.view={mode:'current',selectionDecisionIds:[entry('decision-18').id]};
const pending=await validateBundle(bundle);
expect(pending,'indeterminate');
const affected=reviewRecord(record).stale;
assert.deepEqual(affected.map(key),['assessment-16','decision-16','assessment-18','decision-18']);
assert.ok(!affected.includes(entry('assessment-17').id));
writeFileSync(join(folder,'late-pending.record.json'),JSON.stringify(record)+'\n');
// Explicitly retain only the still-correct propositions. The inventory is still incomplete.
// Neither the decision nor its rationale carries an obsolete copy count.
append({type:'Decision',id:id('retain'),attribution:entry('decision-18').attribution,
  targetInvestigationId:record.investigationId,disposition:'retained',reviewedEntryIds:affected,
  triggeringEntryIds:[id('revised-manifest')],selectedInputIds:[id('late-observation'),...affected],
  rationale:'The new summary replaces the count for this review. Two copies are verified and 238 remain unresolved. The complete-population question is still unknown. Keep the handoff with this correction attached.',
  policyStatus:{status:'notApplicable'},authorityStatus:{status:'notApplicable'}});
record.view.selectionDecisionIds.push(id('retain'));
const after=await validateBundle(bundle);
expect(after,'pass');
assert.equal(reviewRecord(record).status,'pass');
assert.ok(reviewRecord(record).open.includes(entry('instance-16').id));
writeFileSync(join(folder,'late-reviewed.record.json'),JSON.stringify(record)+'\n');
console.log(JSON.stringify({before:scope.counts,after:late.counts,changed:diffs.map(x=>x.member),
  affected:affected.map(key),currentAfterCorrection:pending.status,currentAfterReview:after.status}));
