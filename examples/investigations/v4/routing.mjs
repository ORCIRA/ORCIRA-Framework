// Additional readiness checks for complete synthetic Core histories after validateBundle.
// This checks references and scope. Fictional material cannot establish authenticity.
import { isDeepStrictEqual } from 'node:util';

const matches = new Set(['primary-match', 'independent-match', 'restored-event-match']);
const validations = new Set(['primary-validation', 'independent-validation', 'restored-provenance', 'restored-corroboration']);
const text = s => typeof s === 'string' && s.trim().length > 0;
const bounds = t => [Date.parse(t?.start), Date.parse(t?.end)];
function material(ref) {
  if (ref?.type !== 'EvidenceReference') return;
  if (ref.integrity?.digest) return JSON.stringify([ref.integrity.algorithm, ref.integrity.digest]);
  if (ref.locator) return ref.locator;
  // Generated source labels and entry IDs change on every step, even for copies.
  if (text(ref.description)) return ref.description.trim().replace(/\s+/g, ' ');
}

// metadata.resume maps each required key to earlier Assessment IDs in this history.
function proves(key, prior, now) {
  if (!prior || prior.scope !== now.scope) return false;
  switch (key) {
    case 'matching-record': return prior.outcome === 'yes' && matches.has(prior.rule);
    case 'validated-event': return prior.outcome === 'yes' && validations.has(prior.rule);
    case 'own-bound-assessment-evidence': return prior.questionId === now.questionId;
    case 'retained-assessment-record': return true;
    default: return false;
  }
}

export function checkRoutes(definition, record) {
  const reasons = [];
  const flag = (entry, reason) => reasons.push(entry.id + ' ' + reason);
  const questions = new Map(definition.questions.map(q => [q.id, q]));
  const routes = new Map(definition.transitions.map(t => [t.id, t]));
  const starts = new Set(definition.entryQuestionIds);
  const history = [...record.entries].sort((a,b) => Date.parse(a.recordedAt) - Date.parse(b.recordedAt));
  const entries = new Map(), visits = new Map(), proofs = new Map(), pending = new Map();
  const unassessed = new Set(), seenMaterial = new Map();

  for (const e of history) {
    if (entries.has(e.id)) flag(e, 'duplicate entry identity');
    if (e.type === 'QuestionInstance') {
      const q = questions.get(e.questionId);
      if (!q || e.definitionRef?.id !== definition.id || e.definitionRef.version !== definition.version) {
        flag(e, 'unknown question or definition');
        continue;
      }
      const [start,end] = bounds(e.timeContext);
      if (e.timeContext?.status !== 'bounded' || !(start < end)) flag(e, 'requires a bounded interval');
      const subjects = [];
      for (const [name, spec] of Object.entries(q.parameters)) {
        const value = e.parameterBindings?.[name];
        if (!spec.required && value === undefined) continue;
        if (spec.bindsTo === 'timeContext') {
          if (!isDeepStrictEqual(value, e.timeContext)) flag(e, 'time binding mismatch');
        } else if (spec.bindsTo?.startsWith('subject:')) {
          const field = spec.bindsTo.slice(8);
          if (!text(value) || value !== e.subjectBindings?.[field]) flag(e, 'unbound subject ' + field);
          subjects.push([field, value]);
        } else if (value == null || value.status === 'unresolved') flag(e, 'unbound parameter ' + name);
      }
      const scope = JSON.stringify([q.metadata.domain, subjects.sort(([a],[b]) => a.localeCompare(b)), start, end]);
      const visit = { questionId:q.id, scope, rule:q.metadata.source?.references?.[0]?.rule };
      visits.set(e.id, visit);
      unassessed.add(e.id);
      if (e.origin.kind === 'transition') {
        const lead = pending.get(e.id);
        if (!lead || lead.decision !== e.origin.originDecisionId || lead.question !== q.id)
          flag(e, 'mismatched target or originating decision');
        pending.delete(e.id);
      } else {
        if (e.origin.kind !== 'entry' || !starts.has(q.id)) flag(e, 'requires a designated entry or selected lead');
        for (const key of q.metadata.resumePrerequisites ?? []) {
          const ids = e.metadata?.resume?.[key];
          if (!Array.isArray(ids) || !ids.length || !ids.every(id => proves(key, proofs.get(id), visit)))
            flag(e, 'missing scoped resume proof for ' + key);
        }
      }
    }
    if (e.type === 'Assessment') {
      const visit = visits.get(e.targetInstanceId);
      if (!visit || e.applicability?.status !== 'applicable' || !['yes','no','unknown'].includes(e.outcome)) {
        flag(e, 'requires an applicable assessment of an earlier visit');
        continue;
      }
      unassessed.delete(e.targetInstanceId);
      const evidence = new Set();
      for (const input of e.inputs) {
        const obs = entries.get(input.entryId);
        if (obs?.type !== 'Observation' || !text(obs.statement) || !text(obs.method)) continue;
        if (e.outcome !== 'unknown' && input.role === 'context') continue;
        for (const id of obs.evidenceRefIds) {
          const key = material(entries.get(id));
          if (key) evidence.add(key);
        }
      }
      const key = JSON.stringify([visit.questionId, visit.scope]);
      const seen = seenMaterial.get(key) ?? new Set();
      if (!evidence.size) flag(e, 'missing direct observation and evidence basis');
      else if (![...evidence].some(k => !seen.has(k))) flag(e, 'same context requires new evidence');
      else proofs.set(e.id, { ...visit, outcome:e.outcome, instance:e.targetInstanceId });
      for (const basis of evidence) seen.add(basis);
      seenMaterial.set(key, seen);
    }
    if (e.type === 'Decision' && e.disposition === 'transition') {
      const source = proofs.get(e.selectedAssessmentId);
      for (const s of e.selections ?? []) {
        const route = routes.get(s.transitionId);
        if (!source || !route || source.instance !== e.targetInstanceId ||
            source.questionId !== route.sourceQuestionId || source.outcome !== route.guardOutcome)
          flag(e, 'mismatched source assessment, question or guard');
        if (entries.has(s.targetInstanceId) || pending.has(s.targetInstanceId))
          flag(e, 'target visit must be fresh');
        pending.set(s.targetInstanceId, { decision:e.id, question:route?.targetQuestionId });
      }
    }
    entries.set(e.id,e);
  }
  if (!visits.size) reasons.push('No investigation visits');
  for (const id of unassessed) reasons.push(id + ' missing assessment');
  for (const id of pending.keys()) reasons.push(id + ' missing selected target');
  return { status:reasons.length ? 'review' : 'pass', reasons };
}
