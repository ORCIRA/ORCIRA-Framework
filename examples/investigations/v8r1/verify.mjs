import {validateInvestigation} from './validate.mjs';
import {pin} from './fixtures.mjs';
import {checkConclusions} from '../v7/conclusions.mjs';
import {readFileSync,readdirSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {join} from 'node:path';
const base=process.argv[2],load=(k,f)=>JSON.parse(readFileSync(join(base,k,f)));
const result={records:0,claims:0,unknown:0,missingPauseRejected:0,removedPremisesRejected:0,changedOutcomesRejected:0,inventories:0,typedResults:0,missingDetailRejected:0};
for(const f of readdirSync(join(base,'records')).filter(f=>f.endsWith('.json')).sort()){
  const record=load('records',f),plan=load('plans',f);
  assert.equal(record.definitionReferences[0].sha256,pin.sha256);
  assert.deepEqual(await validateInvestigation(record,plan),{status:'pass',reasons:[]},f);
  for(const entry of record.entries)if(entry.metadata?.pause){
    const value=entry.metadata.pause;
    delete entry.metadata.pause;
    assert.equal((await validateInvestigation(record,plan)).status,'review');
    result.missingPauseRejected++;
    entry.metadata.pause=value;
  }
  for(const entry of record.entries)if(entry.metadata?.result){
    result.typedResults++;
    const value=entry.metadata.result;
    delete entry.metadata.result;
    assert.equal((await validateInvestigation(record,plan)).status,'review');
    result.missingDetailRejected++;
    entry.metadata.result=value;
  }
  assert.deepEqual(checkConclusions(record,plan),{status:'pass',reasons:[]},f);
  result.records++;
  for(const v of Object.values(plan.visits))if(v.members)result.inventories++;
  for(const c of record.metadata.conclusions){
    result.claims++;
    if(c.outcome==='unknown')result.unknown++;
    const old=c.outcome;
    c.outcome=old==='yes'?'no':'yes';
    assert.equal(checkConclusions(record,plan).status,'review');
    result.changedOutcomesRejected++;
    c.outcome=old;
    for(let i=0;i<c.inputs.length;i++){
      const [removed]=c.inputs.splice(i,1);
      assert.equal(checkConclusions(record,plan).status,'review');
      result.removedPremisesRejected++;
      c.inputs.splice(i,0,removed);
    }
  }
}
assert.deepEqual([result.records,result.claims,result.unknown,result.removedPremisesRejected],[47,341,74,706]);
assert.deepEqual([result.typedResults,result.inventories],[32,7]);
assert.equal(result.missingPauseRejected,result.unknown);
writeFileSync(join(base,'validation.json'),JSON.stringify(result,null,2)+'\n');
console.log(result);
