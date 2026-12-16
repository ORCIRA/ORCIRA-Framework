// Project just the evidence dependencies in the recorded trials into exchange entry
// form. The narrative trials are not full, signed or receiver-validated exchanges.
import {readFileSync} from 'node:fs';
import {withdrawalImpact} from '../impact.mjs';
import assert from 'node:assert/strict';

const study = JSON.parse(readFileSync(process.argv[2],'utf8'));
const input = entryId => ({entryId,role:'supports'});
let corrections=0, rechecks=0, indirect=0;
for (const scenario of study.cases) {
  for (const arm of ['guided','open']) {
    const {reports,effects,steps}=scenario[arm];
    for (const [i,change] of effects.entries()) {
      const {active,stale,ids,end}=reports[i];
      const entries=active.map(id=>({type:'EvidenceReference',id}));
      const visit=id=>'v'+id;
      for (const s of steps.slice(0,end)) {
        if(stale.includes(s.id))continue;
        const inputs=s.uses.map(x=>input(visit(x)));
        if(s.refs.length) {
          entries.push({id:'o'+s.id,type:'Observation',evidenceRefIds:s.refs});
          inputs.push(input('o'+s.id));
        }
        entries.push({id:visit(s.id),type:'Assessment',inputs});
      }
      const conclusions=ids.map(id=>({claimId:id,inputs:[input(visit(id))]}));
      const impact=withdrawalImpact({entries,metadata:{conclusions}},change.withdrawn);
      assert.deepEqual(impact.assessments,change.affected.map(visit));
      assert.deepEqual(impact.claims.map(x=>x.claimId).sort((a,b)=>a-b),change.reported);
      assert.deepEqual(impact.observations,change.direct.map(id=>'o'+id));
      corrections++;
      rechecks+=impact.assessments.length;
      indirect+=impact.assessments.length-impact.observations.length;
    }
  }
}
assert.equal(corrections,48);
console.log({corrections,rechecks,indirect});
