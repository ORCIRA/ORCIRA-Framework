// Supplement to validateBundle for complete, ordered, single-handoff examples.
// The exchange validator remains responsible for the schema, pins, route guards,
// reference types and revision identities. This profile evaluates recorded links.
// It cannot establish the truth of a statement or the authenticity of its source.
const handoffQuestion = 'urn:orcira:core:handoff';
const assessed = r => r.type === 'Assessment';
const decision = r => r.type === 'Decision';
const visit = r => r.type === 'QuestionInstance';
const isReview = r => decision(r) && r.reviewedEntryIds?.length;

// Traversal alone supplies no evidence. Only explicit reasoning inputs propagate
// a correction across branches. In particular a shared parent is not a join.
function inputs(row) {
  const refs = (row.relationships ?? []).filter(r => r.role !== 'derivedFrom').map(r => r.entryId);
  if (row.policyBinding) refs.push(row.policyBinding.policyRefId);
  if (row.type === 'Observation') refs.push(...row.evidenceRefIds);
  if (row.type === 'AuthorityAssertion') refs.push(...row.basisReferences);
  if (row.type === 'ActionRecord' && row.decisionId) refs.push(row.decisionId);
  if (assessed(row)) refs.push(row.targetInstanceId, ...row.inputs.map(i => i.entryId));
  if (decision(row)) refs.push(row.targetInstanceId, row.selectedAssessmentId,
    ...row.selectedInputIds ?? [], ...row.policyStatus?.policyRefIds ?? [],
    ...row.authorityStatus?.authorityRefIds ?? [], ...row.triggeringEntryIds ?? [],
    ...row.replacementEntryIds ?? []);
  return refs.filter(Boolean);
}

// Track change identities, including a second correction of a reviewed source.
// A selected, retained review must explicitly account for every affected entry
// and its triggering changes. Other dispositions need a new supported finding.
function changes(rows, byId, retired, selected, investigationId) {
  const dependents = new Map();
  for (const row of rows) for (const id of inputs(row)) {
    if (!dependents.has(id)) dependents.set(id, []);
    dependents.get(id).push(row.id);
  }
  const reviews = rows.filter(r => isReview(r) && !retired.has(r.id));
  const events = new Map();
  const pending = [];
  for (const row of rows) if (row.supersedes) pending.push([row.supersedes.entryId, row.id]);
  for (const review of reviews) if (review.disposition !== 'retained')
    for (const id of review.reviewedEntryIds) pending.push([id, review.id]);
  while (pending.length) {
    const [id, event] = pending.pop();
    if (!events.has(id)) events.set(id, new Set());
    if (events.get(id).has(event)) continue;
    events.get(id).add(event);
    for (const target of dependents.get(id) ?? []) pending.push([target, event]);
  }

  const resolved = new Set(), contested = new Set();
  for (const review of reviews) {
    const covered = new Set();
    for (let id of review.triggeringEntryIds ?? []) {
      while (id && !covered.has(id)) {
        covered.add(id);
        id = byId.get(id)?.supersedes?.entryId;
      }
    }
    const basis = [...review.reviewedEntryIds, ...inputs(review)];
    const valid = review.disposition === 'retained' && review.targetInvestigationId === investigationId &&
      basis.every(id => [...events.get(id) ?? []].every(e => covered.has(e)));
    for (const id of review.reviewedEntryIds) {
      if (!valid) contested.add(id);
      else if (selected.has(review.id)) resolved.add(id);
    }
  }
  const affected = rows.filter(r => (assessed(r) || decision(r)) && !isReview(r) &&
    !retired.has(r.id) && events.has(r.id)).map(r => r.id);
  const stale = affected.filter(id => !resolved.has(id) || contested.has(id));
  return { affected, stale };
}

// status always describes readiness for current use. historical reports whether
// the original handoff accounted for the work visible when it was recorded.
// open lists instance IDs, never question IDs. A disclosed unknown can pass.
export function reviewRecord(record) {
  const rows = record.entries;
  const byId = new Map(rows.map(r => [r.id, r]));
  const order = new Map(rows.map((r, i) => [r.id, i]));
  const retired = new Set(rows.map(r => r.supersedes?.entryId).filter(Boolean));
  const reasons = [];
  const flag = (issue, id) => reasons.push(id ? issue + ' ' + id : issue);
  if (record.completeness?.exchangeScope !== 'full' || record.omissions?.length) flag('partial-exchange');
  if (byId.size !== rows.length) flag('duplicate-entry');
  const finals = rows.filter(r => decision(r) && r.disposition === 'handoff');
  const final = finals.at(-1);
  if (finals.length !== 1) flag('expected-one-handoff');
  const before = final ? rows.slice(0, order.get(final.id)) : rows;
  const priorRetired = new Set(before.map(r => r.supersedes?.entryId));
  const visits = before.filter(visit);
  const active = before.filter(r => assessed(r) && !priorRetired.has(r.id));
  const handoff = byId.get(final?.targetInstanceId);
  const answer = byId.get(final?.selectedAssessmentId);
  if (visits.filter(r => r.questionId === handoffQuestion).length !== 1 ||
      handoff?.questionId !== handoffQuestion || !active.includes(answer) ||
      answer.targetInstanceId !== handoff.id || answer.outcome !== 'yes')
    flag('handoff-target', final?.id);

  const cited = new Set(answer?.inputs?.map(i => i.entryId));
  const indexed = new Set(final?.selectedInputIds);
  const grouped = Map.groupBy(active, r => r.targetInstanceId);
  for (const lead of visits) {
    const answers = grouped.get(lead.id) ?? [];
    if (answers.length !== 1) flag(answers.length ? 'competing-answers' : 'unassessed-lead', lead.id);
    if (lead.origin.kind === 'transition') {
      const origin = byId.get(lead.origin.originDecisionId);
      if (!origin?.selections?.some(s => s.targetInstanceId === lead.id) ||
          order.get(origin.id) >= order.get(lead.id)) flag('missing-origin', lead.id);
    }
  }
  for (const row of before) {
    if (decision(row)) for (const s of row.selections ?? []) {
      const target = byId.get(s.targetInstanceId);
      if (target?.origin?.originDecisionId !== row.id || !visits.includes(target))
        flag('missing-selected-lead', s.targetInstanceId);
    }
    if (!assessed(row)) continue;
    if (!(order.get(row.targetInstanceId) < order.get(row.id))) flag('missing-prior-visit', row.id);
    for (const input of row.inputs)
      if (!(order.get(input.entryId) < order.get(row.id))) flag('missing-prior-input', row.id);
    if (priorRetired.has(row.id)) continue;
    if (!row.outcome || !row.inputs.some(i => byId.get(i.entryId)?.type === 'Observation'))
      flag('missing-observation', row.id);
    if (row !== answer && !cited.has(row.id)) flag('missing-handoff-input', row.id);
    if (!indexed.has(row.id)) flag('missing-decision-input', row.id);
  }

  const historical = reasons.length ? 'review' : 'pass';
  // New visits or findings after a handoff need a refreshed inventory. Late
  // corrections to its evidence can be reconciled with an attributed review.
  for (const row of rows.slice(before.length + 1))
    if (visit(row) || assessed(row) || (decision(row) && !isReview(row))) flag('later-work', row.id);
  const currentAnswers = Map.groupBy(rows.filter(r => assessed(r) && !retired.has(r.id)), r => r.targetInstanceId);
  const open = rows.filter(visit).filter(r => {
    const answers = currentAnswers.get(r.id);
    return answers?.length !== 1 || !['yes', 'no'].includes(answers[0].outcome);
  }).map(r => r.id);
  const selected = new Set(record.view?.mode === 'current' ? record.view.selectionDecisionIds : []);
  const { affected, stale } = changes(rows, byId, retired, selected, record.investigationId);
  for (const id of stale) flag('unresolved-change', id);
  return { status: reasons.length ? 'review' : 'pass', historical, reasons, open, affected, stale };
}
