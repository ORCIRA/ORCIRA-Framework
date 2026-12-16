// Run from the framework root with Node 24 using node --test PATH/replay.test.mjs.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import test from 'node:test';
import { pathToFileURL } from 'node:url';
import { reviewRecord } from './replay.mjs';

const { validateBundle } = await import(pathToFileURL(resolve('core/v0.1.0-draft.1/index.mjs')));
const load = id => JSON.parse(readFileSync('examples/investigations/v3/' + id + '.bundle.json', 'utf8'));
const entry = (r, key) => r.entries.find(row => row.id.endsWith(':' + key));
const names = ids => ids.map(id => id.split(':').at(-1));
const check = async (bundle, status = 'pass') => {
  const result = await validateBundle(bundle);
  assert.equal(result.status, status, JSON.stringify(result.checks.filter(c => c.status === 'fail')));
};
function append(record, data) {
  const recordedAt = new Date(Date.parse(record.recordedAt) + 1000).toISOString();
  record.recordedAt = recordedAt;
  record.entries.push({ ...data, recordedAt });
  return data.id;
}
function correct(record, source, suffix, statement) {
  return append(record, { ...source, id: 'urn:example:' + suffix, statement,
    supersedes: { entryId: source.id, reason: 'Corrected interpretation of the retained source.' } });
}
function retain(record, reviewedEntryIds, trigger, suffix) {
  return append(record, {
    id: 'urn:example:' + suffix, type: 'Decision', disposition: 'retained',
    attribution: entry(record, 'decision-7').attribution, targetInvestigationId: record.investigationId,
    reviewedEntryIds, selectedInputIds: [trigger], triggeringEntryIds: [trigger],
    rationale: 'The correction refines the time. The finding is still within scope and the dependent conclusions stand.',
    policyStatus: { status: 'notApplicable' }, authorityStatus: { status: 'notApplicable' },
  });
}

test('all original handoffs account for unknowns, independently of later current review', async () => {
  for (const [name, count] of [['soc-signin', 2], ['attachment-host-tool', 1],
    ['cloud-review', 1], ['parallel-followup', 1], ['workload-cloud-egress', 1]]) {
    const b = load(name);
    await check(b);
    const before = structuredClone(b.record);
    const report = reviewRecord(b.record);
    assert.deepEqual(b.record, before);
    assert.equal(report.historical, 'pass');
    assert.equal(report.open.length, count);
    if (name === 'attachment-host-tool') {
      assert.equal(report.status, 'review');
      assert.deepEqual(names(report.stale), ['early-decision-5', 'decision-9']);
    } else assert.equal(report.status, 'pass', report.reasons.join('\n'));
  }
});

test('omitting a known or unknown lead from either handoff reference list needs review', async () => {
  for (const which of ['assessment-3', 'assessment-5']) for (const list of ['answer', 'index']) {
    const b = load('parallel-followup'), r = b.record;
    const target = entry(r, which).id;
    const answer = entry(r, 'assessment-9'), final = entry(r, 'decision-9');
    if (list === 'answer') answer.inputs = answer.inputs.filter(i => i.entryId !== target);
    else final.selectedInputIds = final.selectedInputIds.filter(id => id !== target);
    await check(b);
    const result = reviewRecord(r);
    assert.equal(result.status, 'review');
    assert.deepEqual(result.reasons, [(list === 'answer' ? 'missing-handoff-input ' : 'missing-decision-input ') + target]);
    assert.deepEqual(names(result.open), ['instance-5']);
  }
});

test('mismatched handoff, missing self-reference and unsupported answer are distinguishable', async () => {
  const b = load('cloud-review'), r = b.record;
  const final = entry(r, 'decision-5'), correctId = final.selectedAssessmentId;
  final.selectedAssessmentId = entry(r, 'assessment-3').id;
  await check(b);
  assert.ok(reviewRecord(r).reasons.includes('handoff-target ' + final.id));
  final.selectedAssessmentId = correctId;
  final.selectedInputIds = final.selectedInputIds.filter(id => id !== correctId);
  assert.deepEqual(reviewRecord(r).reasons, ['missing-decision-input ' + correctId]);
  final.selectedInputIds.push(correctId);
  const answer = entry(r, 'assessment-1');
  Object.assign(answer, { inputs: [], zeroInputsReason: 'Unsupported assumption.' });
  await check(b);
  assert.deepEqual(reviewRecord(r).reasons, ['missing-observation ' + answer.id]);
});

test('an opened lead without a finding stays visible and prevents a complete handoff', async () => {
  const b = load('parallel-followup'), r = b.record;
  const omitted = entry(r, 'assessment-5').id;
  r.entries = r.entries.filter(row => row.id !== omitted && !row.id.endsWith(':decision-5'));
  const answer = entry(r, 'assessment-9'), final = entry(r, 'decision-9');
  answer.inputs = answer.inputs.filter(i => i.entryId !== omitted);
  final.selectedInputIds = final.selectedInputIds.filter(id => id !== omitted);
  await check(b);
  const result = reviewRecord(r);
  assert.deepEqual(names(result.open), ['instance-5']);
  assert.deepEqual(result.reasons, ['unassessed-lead ' + entry(r, 'instance-5').id]);
});

test('additional prior inputs create joins, forward references cannot justify earlier findings', async () => {
  const b = load('parallel-followup'), r = b.record;
  const process = entry(r, 'assessment-4'), read = entry(r, 'assessment-3');
  process.inputs.push({ entryId: read.id, role: 'context' });
  await check(b);
  assert.equal(reviewRecord(r).status, 'pass');
  read.inputs.push({ entryId: process.id, role: 'context' });
  assert.ok(reviewRecord(r).reasons.includes('missing-prior-input ' + read.id));
});

test('a corrected observation stales the cited branch and downstream joins only', async () => {
  const b = load('workload-cloud-egress'), r = b.record;
  const original = entry(r, 'observation-4');
  const first = correct(r, original, 'correction-a', original.statement + ' The register check was at 08:49 UTC.');
  await check(b);
  const report = reviewRecord(r);
  assert.equal(report.historical, 'pass');
  assert.equal(report.status, 'review');
  const affected = ['assessment-4', 'decision-4', 'assessment-6', 'decision-6', 'assessment-7', 'decision-7'];
  assert.deepEqual(names(report.stale), affected);
  assert.deepEqual(names(report.open), ['instance-5']);
  r.view = { mode: 'current', selectionDecisionIds: [entry(r, 'decision-7').id] };
  await check(b, 'indeterminate');

  const retained = retain(r, report.stale, first, 'retain-a');
  await check(b, 'indeterminate');
  assert.deepEqual(reviewRecord(r).stale, report.stale);
  r.view.selectionDecisionIds.push(retained);
  await check(b);
  const settled = reviewRecord(r);
  assert.equal(settled.status, 'pass');
  assert.deepEqual(names(settled.affected), affected);
  assert.deepEqual(settled.open, report.open);
  assert.deepEqual(settled.stale, []);

  correct(r, entry(r, 'correction-a'), 'correction-b', 'The ticket scope cannot be read reliably.');
  await check(b, 'indeterminate');
  assert.deepEqual(names(reviewRecord(r).stale), affected);
});

test('reviewing only the last decision does not reconcile its affected inputs', async () => {
  const b = load('workload-cloud-egress'), r = b.record;
  const original = entry(r, 'observation-4');
  const trigger = correct(r, original, 'amendment', original.statement + ' Time corrected to 08:49 UTC.');
  const retained = retain(r, [entry(r, 'decision-7').id], trigger, 'partial-review');
  r.view = { mode: 'current', selectionDecisionIds: [retained] };
  await check(b, 'indeterminate');
  assert.deepEqual(names(reviewRecord(r).stale), ['assessment-4', 'decision-4', 'assessment-6', 'decision-6', 'assessment-7']);
});
