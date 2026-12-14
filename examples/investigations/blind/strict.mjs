import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {reviewRecord} from '../v4/replay.mjs';
import {checkRoutes} from '../v4/routing.mjs';
import assert from 'node:assert/strict';
const [core,folder,list]=process.argv.slice(2);
const load=p=>JSON.parse(readFileSync(p,'utf8'));
const graph=load(core);
const checks={};
for(const item of load(list)){
  const record=load(join(folder,item.id+'.record.json'));
  const routing=checkRoutes(graph,record);
  const review=reviewRecord(record);
  const visits=record.entries.filter(e=>e.type==='QuestionInstance');
  const assessments=record.entries.filter(e=>e.type==='Assessment');
  const obs=record.entries.filter(e=>e.type==='Observation');
  const decisions=record.entries.filter(e=>e.type==='Decision');
  assert.equal(visits.length,item.steps.length);
  item.steps.forEach((s,i)=>{
    assert.equal(visits[i].questionId,'urn:orcira:core:'+s.q);
    assert.deepEqual(visits[i].timeContext,s.window);
    for (const [name,label] of Object.entries(s.bindings)) {
      assert.equal(visits[i].metadata.subjectLabels[visits[i].subjectBindings[name]], label);
    }
    assert.equal(assessments[i].outcome,s.answer);
    assert.equal(obs[i].statement,s.evidence);
    assert.deepEqual(obs[i].metadata.packetRefs,s.packetRefs);
    if(s.from) assert.equal(visits[i].origin.originDecisionId,decisions[s.from-1].id);
    else assert.equal(visits[i].origin.kind,'entry');
  });
  checks[item.id]={routing:routing.status,handoff:review.status,issues:[...routing.reasons,...review.reasons]};
}
console.log(JSON.stringify(checks));
