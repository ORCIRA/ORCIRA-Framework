// Additional checks after validateBundle. A stopped lead can be a valid route.
// Only checkInvestigation evaluates whether a complete case is ready to hand off.
import { isDeepStrictEqual } from 'node:util';
import { checkRoutes as checkBranch } from '../v4/routing.mjs';
import { reviewRecord } from '../v4/replay.mjs';

const H = 'urn:orcira:core:handoff';
const text = value => typeof value === 'string' && !!value.trim();
const result = reasons => ({ status: reasons.length ? 'review' : 'pass', reasons });

export function checkRoutes(graph, record) {
  if (graph.version !== '4.0.0-draft.5') return result(['Unexpected Core draft']);
  const questions = new Map(graph.questions.map(q => [q.id,q]));
  const terminal = questions.get(H);
  if (!graph.entryQuestionIds.includes(H) ||
      !isDeepStrictEqual(terminal?.metadata.resumePrerequisites, ['case-inventory']))
    return result(['Missing case inventory rule']);
  // The old checker only knows per-question resume proofs. Handle the one
  // case-wide rule here, leaving its original version and graph bytes intact.
  const { reasons } = checkBranch({ ...graph, questions:graph.questions.map(q => q !== terminal ? q :
    { ...q, metadata:{ ...q.metadata, resumePrerequisites:[] } }) }, record);
  const seen = new Map(), leads = new Set(), answers = new Map(), retired = new Set();
  let handoff, time = -Infinity;
  for (const row of record.entries) {
    const flag = reason => reasons.push(row.id + ' ' + reason);
    const stamp = Date.parse(row.recordedAt);
    if (!(stamp >= time)) flag('history out of order');
    time = stamp;
    if (row.supersedes) retired.add(row.supersedes.entryId);
    if (row.type === 'QuestionInstance') {
      if (handoff) flag('visit after inventory');
      if (row.questionId === H) {
        handoff = row.id;
        if (!leads.size || [...leads].some(id => !answers.has(id) || retired.has(answers.get(id))))
          flag('case inventory requires assessed leads');
      } else leads.add(row.id);
      const keys = questions.get(row.questionId)?.metadata.resumePrerequisites ?? [];
      for (const [key, ids] of Object.entries(row.metadata?.resume ?? {})) {
        if (row.origin.kind !== 'entry' || !keys.includes(key) || key === 'case-inventory' ||
            !Array.isArray(ids) || ids.some(id => retired.has(id))) flag('invalid or retired resume proof');
      }
    }
    if (row.type === 'Assessment') {
      const visit = seen.get(row.targetInstanceId);
      if (handoff && visit?.id !== handoff) flag('finding after inventory');
      answers.set(row.targetInstanceId, row.id);
      // A resume is also a reasoning dependency. It must participate in late
      // corrections, which follow explicit inputs rather than navigation.
      const proofs = Object.values(visit?.metadata?.resume ?? {}).flat();
      if (proofs.some(id => retired.has(id) ||
          !row.inputs.some(i => i.entryId === id && i.role === 'context')))
        flag('missing active resume dependency');
      const needed = {yes:'supports',no:'contradicts'}[row.outcome];
      if (needed && !row.inputs.some(i => i.role === needed && seen.get(i.entryId)?.type === 'Observation'))
        flag('direct observation must agree with the selected answer role');
      if (questions.get(visit?.questionId)?.metadata.assessmentEvidence === 'visit-bound') {
        const direct = row.inputs.filter(i => seen.get(i.entryId)?.type === 'Observation' &&
          (row.outcome === 'unknown' || i.role !== 'context'));
        const valid = ({entryId}) => {
          const obs = seen.get(entryId);
          return obs.metadata?.examinedFor === visit.id && !retired.has(entryId) &&
            Date.parse(obs.recordedAt) >= Date.parse(visit.recordedAt) &&
            isDeepStrictEqual(obs.eventTime, visit.timeContext) && text(obs.statement) && text(obs.method) &&
            obs.evidenceRefIds.length > 0 && obs.evidenceRefIds.every(id =>
              seen.get(id)?.type === 'EvidenceReference' && !retired.has(id) &&
              Date.parse(seen.get(id).recordedAt) <= Date.parse(obs.recordedAt));
        };
        if (!direct.length || !direct.every(valid)) flag('requires direct evidence bound to this visit');
      }
    }
    seen.set(row.id,row);
  }
  return result(reasons);
}

export function checkInvestigation(graph, record) {
  const review = reviewRecord(record);
  return { ...review, ...result([...checkRoutes(graph,record).reasons, ...review.reasons]) };
}
