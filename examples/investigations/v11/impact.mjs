// Project a known withdrawal over a previously validated exchange snapshot.
// It is a review queue. No entry is edited and no outcome is assigned.
export function withdrawalImpact(record, withdrawnIds) {
  const entries = new Map();
  const affected = new Set(withdrawnIds);
  if (!Array.isArray(withdrawnIds) || !affected.size || affected.size !== withdrawnIds.length)
    throw new Error('Identify distinct withdrawn evidence or findings');
  const observations = [], assessments = [], claims = [], causes = [];
  function sources(ids) {
    if (!Array.isArray(ids) || !ids.length || ids.some(id => !entries.has(id)))
      throw new Error('Missing or forward evidence dependency');
    return ids.filter(id => affected.has(id));
  }
  for (const e of record.entries) {
    if (!e.id || entries.has(e.id)) throw new Error('Missing or duplicate entry');
    let prior = [];
    if (e.type === 'Observation') prior = sources(e.evidenceRefIds);
    if (e.type === 'Assessment') prior = sources(e.inputs.map(x => x.entryId));
    if (prior.length) {
      affected.add(e.id);
      causes.push({entryId:e.id, because:prior});
    }
    if (affected.has(e.id)) {
      if (e.type === 'Observation') observations.push(e.id);
      else if (e.type === 'Assessment') assessments.push(e.id);
      else if (e.type !== 'EvidenceReference') throw new Error('Use evidence, an observation or a finding');
    }
    entries.set(e.id,e);
  }
  if (withdrawnIds.some(id => !entries.has(id))) throw new Error('Unknown withdrawal');
  for (const claim of record.metadata?.conclusions ?? []) {
    const because = sources(claim.inputs.map(x => x.entryId));
    if (because.length) claims.push({claimId:claim.claimId,because});
  }
  return {observations,assessments,claims,causes};
}
