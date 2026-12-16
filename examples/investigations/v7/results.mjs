/**
 * Check structured findings against one visit's answer and active direct citations.
 * The caller binds subject, Core parameters (including the URI countClaim and its
 * numeric target), window and exhibit contents to that visit. IDs are opaque strings.
 * Each evidentiary row carries its own nonempty exhibitIds. A pass establishes
 * internal consistency only. See results.test.mjs for complete example records.
 */
function requireFact(ok, reason) {
  if (!ok) throw new Error(reason)
}

function fields(row, allowed) {
  requireFact(row && typeof row === 'object' && !Array.isArray(row), 'Expected a result object')
  const keys = allowed.split(' ')
  for (const key of Object.keys(row)) requireFact(keys.includes(key), 'Unexpected field ' + key)
}

function id(value, name) {
  requireFact(typeof value === 'string' && value.length && value.trim() === value, 'Invalid ' + name)
  return value
}

function ids(row, names) {
  for (const key of names.split(' ')) id(row[key], key)
}

function list(value, name, empty = false) {
  requireFact(Array.isArray(value) && (empty || value.length), 'Expected ' + name)
  return value
}

function uniqueIds(values, name) {
  const found = new Set()
  for (const value of list(values, name)) {
    requireFact(!found.has(id(value, name)), 'Duplicate ' + name)
    found.add(value)
  }
  return found
}

function instant(value) {
  const iso = /^\d{4}-\d\d-\d\dT(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?:\.\d{1,3})?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)$/
  requireFact(iso.test(id(value, 'timestamp')) && Number.isFinite(Date.parse(value)) &&
    new Date(value.slice(0, 10) + 'T00:00:00Z').toISOString().startsWith(value.slice(0, 10)), 'Invalid timestamp')
  return Date.parse(value)
}

function interval(value) {
  fields(value, 'status start end')
  const start = instant(value.start), end = instant(value.end)
  requireFact(value.status === 'bounded' && start <= end, 'Expected a bounded interval')
  return { start, end }
}

const contains = (span, time) => span.start <= time && time <= span.end
const verdict = (yes, no) => yes === no ? 'unknown' : yes ? 'yes' : 'no'
const common = 'subject window'

// Each record has one classification. Copies point to another observation, never
// to a new occurrence. Ambiguous observations stay explicit, even in a closed set.
function distinct(r, cite) {
  fields(r, common + ' eventKind scopeId identityRule countClaim target lowerBound exactCount coverage observations')
  ids(r, 'eventKind scopeId identityRule countClaim')
  interval(r.window)
  requireFact(Number.isSafeInteger(r.target) && r.target >= 0, 'Invalid proposed count')
  fields(r.coverage, 'complete sourceIds exhibitIds')
  cite(r.coverage)
  requireFact(typeof r.coverage.complete === 'boolean', 'Missing source coverage decision')
  const sources = uniqueIds(r.coverage.sourceIds, 'source ID')
  const occurrences = new Set(), records = new Map()
  let exact = r.coverage.complete
  for (const row of list(r.observations, 'observations', true)) {
    const base = 'recordId sourceId kind exhibitIds '
    ids(row, 'recordId sourceId')
    cite(row)
    requireFact(sources.has(row.sourceId), 'Observation outside declared sources')
    requireFact(!records.has(row.recordId), 'Duplicate observation ID')
    records.set(row.recordId, row)
    if (row.kind === 'event') {
      fields(row, base + 'namespace occurrenceId')
      ids(row, 'namespace occurrenceId')
      occurrences.add(JSON.stringify([row.namespace, row.occurrenceId]))
    } else if (row.kind === 'copy') {
      fields(row, base + 'copyOf')
      ids(row, 'copyOf')
    } else {
      requireFact(row.kind === 'unresolved', 'Invalid observation kind')
      fields(row, base + 'reason')
      ids(row, 'reason')
      exact = false
    }
  }
  const resolved = new Set()
  for (let row of records.values()) {
    const seen = new Set()
    while (row.kind === 'copy' && !resolved.has(row.recordId)) {
      requireFact(!seen.has(row.recordId), 'Cyclic derivation')
      seen.add(row.recordId)
      row = records.get(row.copyOf)
      requireFact(row, 'Missing original observation')
    }
    for (const key of seen) resolved.add(key)
  }
  const count = occurrences.size
  requireFact(r.lowerBound === count, 'Lower bound disagrees with stable event keys')
  if ('exactCount' in r) requireFact(r.exactCount === (exact ? count : null), 'Unsupported exact count')
  if (count > r.target) return 'no'
  return exact ? (r.target === count ? 'yes' : 'no') : 'unknown'
}

function lineage(r, cite) {
  fields(r, common + ' sourceRecord derivedRecord assertionId assertion traces')
  ids(r, 'sourceRecord derivedRecord assertionId assertion')
  requireFact(r.sourceRecord !== r.derivedRecord, 'Expected two distinct records')
  let copied = false, independent = false
  for (const trace of list(r.traces, 'assertion traces')) {
    const base = 'kind assertionId exhibitIds '
    cite(trace)
    requireFact(trace.assertionId === r.assertionId, 'Trace concerns a different assertion')
    if (trace.kind === 'derivation') {
      fields(trace, base + 'path')
      uniqueIds(trace.path, 'provenance path record')
      requireFact(trace.path[0] === r.sourceRecord && trace.path.at(-1) === r.derivedRecord,
        'Derivation does not connect these records')
      copied = true
    } else if (trace.kind === 'independent') {
      fields(trace, base + 'recordId originRecord')
      requireFact(trace.recordId === r.derivedRecord && id(trace.originRecord, 'origin') !== r.sourceRecord,
        'Independent origin must concern the second record and differ from the first')
      independent = true
    } else {
      fields(trace, base + 'reason')
      requireFact(['similarity', 'timing', 'unresolved'].includes(trace.kind), 'Invalid trace kind')
      ids(trace, 'reason')
    }
  }
  return verdict(copied, independent)
}

const memberFields = 'memberId sourceId status sampledAt collection exhibitIds completeList'
function finding(row, scope, cite) {
  ids(row, 'memberId sourceId')
  cite(row)
  requireFact(('sampledAt' in row) !== ('collection' in row), 'Supply one sample time or collection interval')
  const window = interval(scope.window)
  const sample = 'sampledAt' in row ? instant(row.sampledAt) : null
  const span = sample === null ? interval(row.collection) : { start: sample, end: sample }
  requireFact(span.end <= window.end && (row.status === 'stale' || span.start >= window.start),
    'Finding outside its inventory window')
  if (row.status === 'omitted') {
    const proof = row.completeList
    fields(proof, 'complete populationId disposition sourceId exhibitIds')
    cite(proof)
    requireFact(proof.complete === true && proof.populationId === scope.populationId &&
      proof.disposition === scope.disposition && proof.sourceId === row.sourceId,
      'Omission needs a complete list for this population, source and test')
    return 'no'
  }
  requireFact(!('completeList' in row), 'Unexpected list evidence')
  if (row.status === 'positive') return 'yes'
  if (row.status === 'explicit-negative') return 'no'
  requireFact(['failed', 'silent', 'stale', 'conflict', 'unresolved'].includes(row.status), 'Invalid member status')
  return 'unknown'
}

function member(r, cite) {
  fields(r, common + ' populationId disposition ' + memberFields)
  ids(r, 'populationId disposition')
  return finding(r, r, cite)
}

// One dated result per listed member. A conflicting observation is unresolved.
// Two opposed active findings for the same ID demonstrate an inventory defect.
function inventory(r, cite) {
  fields(r, common + ' populationId inclusionRule disposition sourceId manifest members')
  ids(r, 'populationId inclusionRule disposition sourceId')
  interval(r.window)
  const m = r.manifest
  fields(m, 'complete memberIds omissions exhibitIds')
  cite(m)
  requireFact(typeof m.complete === 'boolean', 'Missing manifest coverage decision')
  const roster = new Set()
  for (const key of list(m.memberIds, 'manifest IDs', true)) roster.add(id(key, 'member ID'))
  let defect = roster.size !== m.memberIds.length
  const omissions = new Set()
  for (const gap of list('omissions' in m ? m.omissions : [], 'manifest omissions', true)) {
    fields(gap, 'memberId exhibitIds')
    cite(gap)
    ids(gap, 'memberId')
    requireFact(!roster.has(gap.memberId) && !omissions.has(gap.memberId), 'Invalid manifest omission')
    omissions.add(gap.memberId)
    defect = true
  }
  let unresolved = !m.complete
  const answers = new Map()
  for (const row of list(r.members, 'member findings', true)) {
    fields(row, memberFields + ' answer')
    const expected = finding(row, r, cite)
    requireFact(roster.has(row.memberId), 'Finding outside the manifest')
    requireFact(row.answer === expected, 'Unsupported answer for member ' + row.memberId)
    if (answers.has(row.memberId)) {
      const prior = answers.get(row.memberId)
      requireFact(prior !== 'unknown' && expected !== 'unknown' && prior !== expected,
        'Expected one active finding per member or opposing findings')
      defect = true
      answers.set(row.memberId, 'unknown')
    } else answers.set(row.memberId, expected)
    unresolved ||= expected === 'unknown'
  }
  requireFact(answers.size === roster.size, 'Retain a dated result or gap for every manifest member')
  return defect ? 'no' : unresolved ? 'unknown' : 'yes'
}

// A tag is usable only when its cited history resolves to one physical identifier
// at the transfer time. A different tag location alone is never a contradiction.
function custody(r, cite) {
  fields(r, common + ' assetId transferId fromParty toParty hardware facts')
  ids(r, 'assetId transferId fromParty toParty')
  requireFact(r.fromParty !== r.toParty, 'Expected distinct transfer parties')
  const window = interval(r.window), history = []
  if ('hardware' in r) {
    fields(r.hardware, 'serialId exhibitIds tagHistory')
    ids(r.hardware, 'serialId')
    cite(r.hardware)
    if ('tagHistory' in r.hardware) {
      for (const entry of list(r.hardware.tagHistory, 'tag history', true)) {
        fields(entry, 'tagId serialId window exhibitIds')
        ids(entry, 'tagId serialId')
        cite(entry)
        history.push({ ...entry, span: interval(entry.window) })
      }
    }
  }
  let confirmed = false, excluded = false
  for (const fact of list(r.facts, 'custody evidence')) {
    cite(fact)
    if (['assignment', 'alias', 'sign-in', 'location', 'tag-elsewhere', 'unresolved'].includes(fact.kind)) {
      fields(fact, 'kind detail exhibitIds')
      ids(fact, 'detail')
      continue
    }
    const base = 'kind transferId fromParty toParty exhibitIds '
    requireFact(fact.transferId === r.transferId && fact.fromParty === r.fromParty && fact.toParty === r.toParty,
      'Evidence must address this transfer and both named parties')
    if (fact.kind === 'exclusion') {
      fields(fact, base + 'serialId complete window')
      const span = interval(fact.window)
      requireFact(r.hardware && fact.serialId === r.hardware.serialId && fact.complete === true &&
        span.start === window.start && span.end === window.end, 'Incomplete or unrelated custody register')
      excluded = true
      continue
    }
    requireFact(['handoff', 'witnessed', 'contradiction'].includes(fact.kind), 'Invalid custody evidence kind')
    const extra = fact.kind === 'handoff' ? 'collection' : fact.kind === 'witnessed' ? 'witnessId' : ''
    fields(fact, base + 'serialId tagId transferTime ' + extra)
    const time = instant(fact.transferTime)
    requireFact(contains(window, time), 'Transfer outside its window')
    if (fact.kind === 'handoff') {
      const recorded = interval(fact.collection)
      requireFact(contains(recorded, time) && contains(window, recorded.start) && contains(window, recorded.end),
        'Record must cover the transfer time within the stated window')
    } else if (fact.kind === 'witnessed') ids(fact, 'witnessId')
    requireFact(('serialId' in fact) !== ('tagId' in fact), 'Expected a serial or tag')
    if ('serialId' in fact) {
      requireFact(r.hardware && fact.serialId === r.hardware.serialId, 'Unbound physical identifier')
    } else {
      ids(fact, 'tagId')
      const matches = new Set(history.filter(h => h.tagId === fact.tagId && contains(h.span, time)).map(h => h.serialId))
      if (matches.size !== 1 || !matches.has(r.hardware?.serialId)) continue
    }
    if (fact.kind === 'contradiction') excluded = true
    else confirmed = true
  }
  return verdict(confirmed, excluded)
}

const checks = new Map(Object.entries({ distinct, lineage, member, inventory, custody }))

/** Return the first reason for review. Invalid or unsupported input never passes. */
export function checkResult(q, answer, result, exhibitIds) {
  try {
    requireFact(checks.has(q), 'Unsupported result profile')
    const active = uniqueIds(exhibitIds, 'active exhibit ID')
    const cite = row => {
      for (const key of uniqueIds(row?.exhibitIds, 'exhibit reference')) {
        requireFact(active.has(key), 'Exhibit is not an active direct citation: ' + key)
      }
    }
    requireFact(result && typeof result === 'object' && !Array.isArray(result), 'Missing result')
    if ('subject' in result) ids(result, 'subject')
    const expected = checks.get(q)(result, cite)
    requireFact(answer === expected, 'Evidence supports ' + expected + ' for ' + q)
    return { status: 'pass', reasons: [] }
  } catch (error) {
    return { status: 'review', reasons: [error.message] }
  }
}
