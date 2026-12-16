// Compare unchanged simulated claims in memory. Preserve the source file and original pin.
// The input files come from the frozen draft.9 replay using the original exhibits.
import {readFileSync,writeFileSync,readdirSync} from 'node:fs';
import {join} from 'node:path';
import assert from 'node:assert/strict';
import {pin,graph,byName} from './fixtures.mjs';
import {validateInvestigation} from './validate.mjs';
const [src,out]=process.argv.slice(2);
const read=(...p)=>JSON.parse(readFileSync(join(src,...p)));
const report={histories:0,claims:0,unknown:0,selected:0,tightened:0,passed:0,exceptions:[]};
for(const f of readdirSync(join(src,'records')).sort()){
  const r=read('records',f),p=read('plans',f);
  assert.equal(r.definitionReferences[0].sha256,graph.metadata.derivedFrom.sha256);
  assert.equal(p.version,graph.metadata.derivedFrom.version);
  report.histories++;
  report.claims+=r.metadata.conclusions.length;
  report.unknown+=r.metadata.conclusions.filter(x=>x.outcome==='unknown').length;
  r.producer.version=p.version=pin.version;
  r.definitionReferences=[pin];
  for(const v of r.entries.filter(e=>e.type==='QuestionInstance')){
    assert.equal(v.definitionRef.sha256,graph.metadata.derivedFrom.sha256);
    v.definitionRef=pin;
    const req=p.visits[v.id];
    if(req.lead){
      report.selected++;
      const edge=byName.get(req.lead.edge.split(':').at(-1));
      assert.ok(edge);
      if(edge.metadata.leadTest)report.tightened++;
    }
  }
  const check=await validateInvestigation(r,p);
  if(check.status==='pass')report.passed++;
  else report.exceptions.push({id:f,...check});
}
writeFileSync(out,JSON.stringify(report,null,2)+'\n');
console.log(report);
assert.equal(report.histories,47);
assert.equal(report.claims,336);
assert.equal(report.passed,47);
