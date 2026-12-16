// Verify each candidate history against its independently supplied review plan.
// The replay generator produces both. This tests consistency of recorded facts.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync, readdirSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {checkConclusions} from '../v7/conclusions.mjs';
import {validateInvestigation} from './validate.mjs';

const base = process.argv[2];
const bytes = readFileSync(new URL('./shared/core.definition.json', import.meta.url));
const graph = JSON.parse(bytes);
const pin = {id: graph.id, version: graph.version, artifact: 'core.definition.json',
  sha256: createHash('sha256').update(bytes).digest('hex')};
assert.equal(pin.version, '4.0.0-draft.9');
const load = (...parts) => JSON.parse(readFileSync(join(base, ...parts)));
const sources = JSON.parse(readFileSync(new URL('../v6/trial/inputs/parents.json', import.meta.url)));
const files = Object.keys(sources).map(k => k + '.json').sort();
assert.equal(files.length, 47);
for (const folder of ['records', 'plans']) {
  assert.deepEqual(readdirSync(join(base, folder)).sort(), files);
}
const proposals = load('proposals.json');
assert.deepEqual(proposals.map(p => [p.case, p.step]), [['01',19],['04',8],['07',12],['10',11],['20',13]]);
for (const p of proposals) {
  assert.equal(p.recordHash, sources[p.case]);
  assert.equal(p.answer, 'yes');
  assert.equal(p.question, 'plan');
}
const result = {pin, records: 0, passed: 0, review: 0, errors: [], archivedProposals: proposals.length,
  claims: 0, unknown: 0, inventories: 0, typedResults: 0, missingPauseRejected: 0,
  missingDetailRejected: 0, removedPremisesRejected: 0, changedOutcomesRejected: 0};

for (const file of files) {
  const record = load('records', file), plan = load('plans', file);
  const cid = file.slice(0, -5);
  assert.deepEqual(record.definitionReferences, [pin]);
  assert.equal(record.metadata.caseId, cid);
  assert.equal(record.metadata.sourceHash, sources[cid]);
  assert.equal(plan.version, pin.version);
  const visits = record.entries.filter(e => e.type === 'QuestionInstance');
  assert.equal(visits.length, record.metadata.conclusions.length);
  for (const v of visits) {
    assert.deepEqual(v.definitionRef, pin);
    assert.notEqual(v.questionId, 'urn:orcira:core:plan');
    assert(!proposals.some(p => p.originalVisit === v.metadata.originalVisit));
  }
  result.records++;
  result.claims += visits.length;
  result.unknown += record.metadata.conclusions.filter(c => c.outcome === 'unknown').length;
  result.inventories += Object.values(plan.visits).filter(v => v.members).length;
  result.typedResults += record.entries.filter(e => e.metadata?.result).length;
  const verdict = await validateInvestigation(record, plan);
  if (verdict.status !== 'pass') {
    result.review++;
    result.errors.push({case: cid, ...verdict});
    continue; // Negative controls cannot receive credit on an already blocked case.
  }
  result.passed++;
  for (const entry of record.entries) {
    for (const [key, counter] of [['pause', 'missingPauseRejected'], ['result', 'missingDetailRejected']]) {
      if (!entry.metadata?.[key]) continue;
      const value = entry.metadata[key];
      delete entry.metadata[key];
      assert.equal((await validateInvestigation(record, plan)).status, 'review', file + ' missing ' + key);
      result[counter]++;
      entry.metadata[key] = value;
    }
  }
  assert.deepEqual(checkConclusions(record, plan), {status: 'pass', reasons: []}, file);
  for (const c of record.metadata.conclusions) {
    const old = c.outcome;
    c.outcome = old === 'yes' ? 'no' : 'yes';
    assert.equal(checkConclusions(record, plan).status, 'review', file);
    result.changedOutcomesRejected++;
    c.outcome = old;
    for (let i = 0; i < c.inputs.length; i++) {
      const [removed] = c.inputs.splice(i, 1);
      assert.equal(checkConclusions(record, plan).status, 'review', file);
      result.removedPremisesRejected++;
      c.inputs.splice(i, 0, removed);
    }
  }
}
assert.deepEqual([result.records, result.claims, result.unknown, result.typedResults, result.inventories],
  [47, 336, 74, 32, 7]);
if (!result.review) {
  assert.deepEqual([result.missingPauseRejected, result.missingDetailRejected,
    result.changedOutcomesRejected, result.removedPremisesRejected], [74, 32, 336, 696]);
}
writeFileSync(join(base, 'validation.json'), JSON.stringify(result, null, 2) + '\n');
console.log(result);
if (result.review) process.exitCode = 1;
