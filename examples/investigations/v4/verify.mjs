import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { checkRoutes } from './routing.mjs';
import { reviewRecord } from './replay.mjs';
import { checkComposition } from '../v2/composition.mjs';
import { validateBundle } from '../../../core/v0.1.0-draft.1/index.mjs';

const folder=process.argv[2];
const read=name=>readFileSync(join(folder,name),'utf8');
const content=read('core.definition.json');
const graph=JSON.parse(content);
const results=[];
for(let i=1;i<=20;i++) {
  const id=String(i).padStart(2,'0');
  const record=JSON.parse(read(id+'.record.json'));
  const bundle={format:'tensor-investigation-bundle',bindingVersion:graph.contractRef.bindingVersion,
    record,definitions:[{path:'core.definition.json',content}]};
  const history=await validateBundle(bundle);
  assert.equal(history.status,'pass',id);
  checkComposition(bundle);
  const routed=checkRoutes(graph,record);
  const reviewed=reviewRecord(record);
  assert.equal(routed.status,'pass',id+JSON.stringify(routed.reasons));
  assert.equal(reviewed.status,'pass',id+JSON.stringify(reviewed.reasons));
  assert.equal(reviewed.open.length,record.entries.filter(r=>r.type==='Assessment' && r.outcome==='unknown').length);
  // Rejection controls use a complete copy. Never amend an earlier saved case.
  const damaged=structuredClone(record);
  const handoff=damaged.entries.at(-1);
  const summary=damaged.entries.find(e=>e.id===handoff.selectedAssessmentId);
  const branch=damaged.entries.find(e=>e.type==='Assessment'&&e.outcome==='unknown');
  assert.ok(branch);
  summary.inputs=summary.inputs.filter(e=>e.entryId!==branch.id);
  handoff.selectedInputIds=handoff.selectedInputIds.filter(e=>e!==branch.id);
  const omitted=reviewRecord(damaged);
  assert.equal(omitted.status,'review');
  assert.ok(omitted.reasons.includes('missing-handoff-input '+branch.id));
  const broken=structuredClone(record);
  broken.entries.find(e=>e.selections?.length).selections[0].transitionId='urn:orcira:core:missing';
  assert.equal(checkRoutes(graph,broken).status,'review');
  results.push({id,omittedLead:'rejected',invalidEdge:'rejected',routes:routed.status,handoff:reviewed.status,unknown:reviewed.open.length});
}
console.log(JSON.stringify(results));
