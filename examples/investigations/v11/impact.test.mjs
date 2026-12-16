import test from 'node:test';
import assert from 'node:assert/strict';
import {withdrawalImpact} from './impact.mjs';
import {build, byName} from './fixtures.mjs';

test('a routing decision does not itself transfer proof',()=>{
  const {record}=build('navigation',{path:[byName.get('Q4-yes-stage')],end:'yes'});
  const first=record.entries.find(x=>x.type==='EvidenceReference');
  const [a,b]=record.entries.filter(x=>x.type==='Assessment');
  assert.deepEqual(withdrawalImpact(record,[first.id]).assessments,[a.id]);
  b.inputs.push({entryId:a.id,role:'supports'});
  record.metadata={conclusions:[{claimId:'affected',inputs:[{entryId:b.id,role:'supports'}]}]};
  const result=withdrawalImpact(record,[first.id]);
  assert.deepEqual(result.assessments,[a.id,b.id]);
  assert.equal(result.claims[0].claimId,'affected');
  assert.equal(b.outcome,'yes');
  assert.throws(()=>withdrawalImpact(record,['absent']));
  assert.throws(()=>withdrawalImpact(record,[a.id,a.id]));
  a.inputs.push({entryId:b.id,role:'supports'});
  assert.throws(()=>withdrawalImpact(record,[first.id]));
});
