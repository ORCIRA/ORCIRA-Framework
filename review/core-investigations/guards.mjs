// Optional review checks for complete, single-handoff fictional v3 histories.
// Run with node guards.mjs [framework-root]. All examples stay in memory.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const root = process.argv[2] || process.cwd();
const load = file => import(pathToFileURL(join(root, file)));
const { validateBundle } = await load('core/v0.1.0-draft.1/index.mjs');
const { checkComposition } = await load('examples/investigations/v2/composition.mjs');
const { replayResponses } = await load('examples/investigations/v2/response.mjs');

async function review(bundle, pack, profile, selectedReviewIds = []) {
  const { record } = bundle;
  const { entries } = record;
  const historical = await validateBundle(bundle);
  assert.equal(record.view.mode, 'historical');
  assert.equal(historical.status, 'pass', 'Requires a structurally valid historical fixture');
  checkComposition(bundle, pack);
  const byId = new Map(entries.map(row => [row.id, row]));
  const decisions = entries.filter(row => row.type === 'Decision' && row.disposition === 'handoff');
  assert.equal(decisions.length, 1, 'This example profile assumes one final handoff');
  const [decision] = decisions;
  const view = { mode: 'current', selectionDecisionIds: [decision.id, ...selectedReviewIds] };
  const current = await validateBundle({ ...bundle, record: { ...record, view } });
  assert.notEqual(current.status, 'fail', 'Current selection must be well formed');
  const stale = new Set(current.unresolvedReviews.filter(r => r.status === 'unresolved').map(r => r.entryId));
  // A recorded review still needs explicit selection in the current view.
  for (const check of current.checks) {
    if (check.requirement !== 'TC-28' || check.status !== 'indeterminate') continue;
    const index = check.path.match(/^\/record\/entries\/(\d+)$/);
    if (index) stale.add(entries[Number(index[1])].id);
  }
  const flags = [];
  const flag = (code, id) => flags.push({ code, id });
  const prefix = entries.slice(0, entries.indexOf(decision));
  const retired = new Set(prefix.map(r => r.supersedes?.entryId));
  const assessments = prefix.filter(r => r.type === 'Assessment');
  const live = assessments.filter(r => !retired.has(r.id));
  const selected = byId.get(decision.selectedAssessmentId);
  const handoff = byId.get(decision.targetInstanceId);
  const references = row => new Set((row?.inputs ?? []).map(i => i.entryId));
  const index = new Set(decision.selectedInputIds);
  if (handoff?.questionId !== profile.handoffQuestion || !live.includes(selected) ||
      selected.targetInstanceId !== handoff.id || !index.has(selected.id)) {
    flag('handoff-target', decision.id);
  } else if (selected.outcome !== 'yes') {
    flag('handoff-unconfirmed', selected.id);
  } else {
    const cited = references(selected);
    for (const visit of prefix.filter(e => e.type === 'QuestionInstance' && e.id !== handoff.id)) {
      const answers = live.filter(a => a.targetInstanceId === visit.id);
      if (answers.length !== 1 || !cited.has(answers[0].id) || !index.has(answers[0].id))
        flag('handoff-lead', visit.id);
    }
    for (const row of assessments.filter(a => retired.has(a.id) && !index.has(a.id)))
      flag('handoff-revision', row.id);
  }
  for (const answer of live) {
    if (['yes', 'no'].includes(answer.outcome) && !answer.inputs.some(i => byId.get(i.entryId)?.type === 'Observation'))
      flag('missing-observation', answer.id);
  }

  // The event stream remains immutable. Limit supplementary policy checks
  // to explicitly configured rules. Preserve existing interpreter review flags.
  const rules = profile.policy?.(pack) ?? {};
  const preview = replayResponses(record, JSON.parse(bundle.definitions[0].content), pack);
  const proposals = preview.matches.map(match => {
    const reasons = [];
    const guard = rules[match.ruleId];
    const bindings = byId.get(match.instanceId).subjectBindings;
    if (match.inputIds.some(id => stale.has(id))) reasons.push('unresolved-input');
    if (match.instanceId === decision.targetInstanceId && (flags.length || current.status !== 'pass'))
      reasons.push('handoff-review');
    if (guard?.bindings && Object.entries(guard.bindings).some(([key, value]) => bindings[key] !== value))
      reasons.push('activity-scope');
    if (guard?.requiresFinding) {
      const { questionId, outcome } = guard.requiresFinding;
      const cited = references(byId.get(match.inputIds[0]));
      const candidates = live.filter(a => cited.has(a.id) && !stale.has(a.id) &&
        byId.get(a.targetInstanceId).questionId === questionId && a.outcome === outcome);
      if (candidates.length !== 1) reasons.push('missing-finding');
    }
    return { rule: match.ruleId, interpreterStatus: match.status, reviewStatus: reasons.length ? 'review' : match.status, reasons };
  });
  const openQuestions = live.filter(a => a.outcome === 'unknown').map(a => a.targetInstanceId);
  const handoffReview = current.status !== 'pass' || flags.length ? 'review' : 'accounted';
  const compositionScope = 'full';
  return { historical: historical.status, current: current.status, handoffReview, compositionScope,
    unresolved: [...stale], openQuestions, flags, proposals };
}

// Local fixture policies are optional. Their narrowly scoped bindings are
// examples and carry no authority to execute, close or change a Core finding.
const profile = {
  handoffQuestion: 'urn:orcira:core:handoff',
  policy: pack => {
    const business = pack.layers.find(layer => layer.id === 'company');
    if (business?.owner !== 'Fictional SOC' || business.version !== '3.0.0') return {};
    return {
      'parallel-followup-response': {
        'handoff-review': { requiresFinding: { questionId: 'urn:orcira:core:bytes', outcome: 'unknown' } },
      },
      'workload-cloud-egress-response': {
        'uncovered-read': { bindings: {
          activity: 'urn:tensor:example:workload-cloud-egress:3.0.0:report-read',
          approvalSource: 'urn:tensor:example:workload-cloud-egress:3.0.0:workload-ticket',
        } },
      },
    }[business.name];
  },
};
const fixture = (name, kind = 'bundle') => JSON.parse(readFileSync(
  join(root, 'examples/investigations/v3', name + '.' + kind + '.json'), 'utf8'));
const attachment = 'attachment-host-tool', parallel = 'parallel-followup';
const cloud = 'cloud-review', workload = 'workload-cloud-egress', signin = 'soc-signin';
const run = (name, bundle = fixture(name), policy = name, reviews = []) =>
  review(bundle, fixture(policy, 'layers'), profile, reviews);
const entry = (bundle, key) => bundle.record.entries.find(r => r.id.endsWith(':' + key));
const proposal = (result, name) => result.proposals.find(p => p.rule === name);
const baseline = {};
for (const name of [signin, workload, attachment, parallel, cloud]) {
  const result = baseline[name] = await run(name);
  assert.equal(result.current, name === attachment ? 'indeterminate' : 'pass');
  assert.deepEqual(result.flags, []);
  assert.ok(result.proposals.every(p => p.reasons.length === 0));
  const bare = { ...fixture(name, 'layers'), layers: [] };
  assert.deepEqual(await review(fixture(name), bare, profile), { ...result, proposals: [] });
}
assert.deepEqual(baseline[attachment].unresolved.map(id => id.split(':').at(-1)).sort(), ['decision-9', 'early-decision-5']);
assert.equal(proposal(baseline[attachment], 'missing-content').reviewStatus, 'review');
assert.equal(proposal(baseline[workload], 'uncovered-read').reviewStatus, 'proposed');
assert.equal(proposal(baseline[parallel], 'handoff-review').reviewStatus, 'proposed');

const controls = {};
const missing = fixture(parallel);
const open = entry(missing, 'assessment-5').id;
const assessment = entry(missing, 'assessment-9'), decision = entry(missing, 'decision-9');
const saved = [assessment.inputs, decision.selectedInputIds];
assessment.inputs = assessment.inputs.filter(i => i.entryId !== open);
decision.selectedInputIds = decision.selectedInputIds.filter(id => id !== open);
const omitted = controls.omittedLead = await run(parallel, missing);
assert.equal(omitted.current, 'pass');
assert.deepEqual(omitted.flags, [{ code: 'handoff-lead', id: entry(missing, 'instance-5').id }]);
assert.equal(proposal(omitted, 'handoff-review').reviewStatus, 'review');
[assessment.inputs, decision.selectedInputIds] = saved;
assert.deepEqual(await run(parallel, missing), baseline[parallel]);

const wrong = fixture(cloud);
const final = entry(wrong, 'decision-5');
final.selectedAssessmentId = entry(wrong, 'assessment-3').id;
const misbound = controls.unrelatedAssessment = await run(cloud, wrong);
assert.equal(misbound.current, 'pass');
assert.deepEqual(misbound.flags, [{ code: 'handoff-target', id: final.id }]);
final.selectedAssessmentId = entry(wrong, 'assessment-5').id;
assert.deepEqual(await run(cloud, wrong), baseline[cloud]);

const changed = fixture(workload);
const activity = entry(changed, 'instance-4');
for (const fields of [activity.subjectBindings, activity.parameterBindings]) fields.activity = 'urn:example:retention-change';
entry(changed, 'assessment-4').rationale = entry(changed, 'observation-4').statement =
  entry(changed, 'evidence-4').description = 'The ticket does not cover this retention change.';
const mismatch = controls.differentActivity = await run(workload, changed);
assert.equal(mismatch.current, 'pass');
assert.deepEqual(mismatch.flags, []);
assert.deepEqual(proposal(mismatch, 'uncovered-read').reasons, ['activity-scope']);
assert.equal(proposal(mismatch, 'workload-plan').reviewStatus, 'proposed');

const foreign = controls.unrelatedPolicy = await run(cloud, fixture(cloud), parallel);
assert.deepEqual(proposal(foreign, 'handoff-review').reasons, ['missing-finding']);

const unsupported = fixture(signin);
const first = entry(unsupported, 'assessment-1');
Object.assign(first, { inputs: [], zeroInputsReason: 'Unsupported assumption.' });
const assumed = controls.missingObservation = await run(signin, unsupported);
assert.deepEqual(assumed.flags, [{ code: 'missing-observation', id: first.id }]);

const revised = fixture(workload);
const previous = entry(revised, 'observation-4');
const correction = {
  ...previous, id: 'urn:example:corrected-observation', recordedAt: '2026-10-13T09:01:00.000Z',
  statement: 'The ticket scope could not be read reliably.',
  supersedes: { entryId: previous.id, reason: 'Corrected scope transcription.' },
};
revised.record.entries.push(correction);
revised.record.recordedAt = correction.recordedAt;
const after = controls.correctedObservation = await run(workload, revised);
assert.equal(after.current, 'indeterminate');
assert.equal(after.unresolved.length, 6);
for (const rule of ['uncovered-read', 'workload-plan']) {
  const match = proposal(after, rule);
  assert.equal(match.interpreterStatus, 'proposed');
  assert.equal(match.reviewStatus, 'review');
  assert.deepEqual(match.reasons, ['unresolved-input']);
}
assert.deepEqual(await run(workload), baseline[workload]);

// A reviewer retains both affected decisions after considering the correction.
// The original unknown survives in history and unresolved delivery remains open.
const reviewed = fixture(attachment);
const later = entry(reviewed, 'assessment-5');
const retained = {
  id: 'urn:example:retained-decisions', type: 'Decision', recordedAt: '2026-10-13T09:02:00.000Z',
  attribution: entry(reviewed, 'decision-9').attribution,
  targetInvestigationId: reviewed.record.investigationId,
  reviewedEntryIds: [entry(reviewed, 'early-decision-5').id, entry(reviewed, 'decision-9').id],
  triggeringEntryIds: [later.id], selectedInputIds: [later.id, entry(reviewed, 'assessment-7').id],
  disposition: 'retained',
  rationale: 'The body receipt still warrants both checks. The handoff retains delivery uncertainty.',
  policyStatus: { status: 'notApplicable' }, authorityStatus: { status: 'notApplicable' },
};
reviewed.record.entries.push(retained);
reviewed.record.recordedAt = retained.recordedAt;
const unselected = await run(attachment, reviewed);
assert.equal(unselected.current, 'indeterminate');
assert.equal(unselected.handoffReview, 'review');
const reconciled = controls.selectedReview = await run(attachment, reviewed, attachment, [retained.id]);
assert.equal(reconciled.current, 'pass');
assert.equal(reconciled.handoffReview, 'accounted');
assert.deepEqual(reconciled.openQuestions, [entry(reviewed, 'instance-7').id]);
assert.deepEqual(reconciled.unresolved, []);

console.log(JSON.stringify({ scope: 'Local example review only', baseline, controls }, null, 2));
