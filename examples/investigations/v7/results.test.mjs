import assert from 'node:assert/strict'
import test from 'node:test'
import { checkResult } from './results.mjs'

// Import examples[q][answer] and exhibitIds for reusable visits. Clone before editing.
// Use the caller's original Core parameter IDs and bounded UTC or offset timestamps.
export const exhibitIds = ['urn:ex:scope', 'urn:ex:a', 'urn:ex:b', 'urn:ex:c']
const [scope, a, b, c] = exhibitIds
const window = { status: 'bounded', start: '2026-12-01T10:00:00Z', end: '2026-12-01T11:00:00Z' }
const at = '2026-12-01T10:30:00Z'
const sourceId = 'urn:source:primary'
const first = { kind: 'event', recordId: 'urn:r:a', sourceId, namespace: 'urn:ns:1', occurrenceId: '8', exhibitIds: [a] }
const copy = { kind: 'copy', recordId: 'urn:r:b', sourceId, copyOf: first.recordId, exhibitIds: [b] }
const other = { ...first, recordId: 'urn:r:c', namespace: 'urn:ns:2', exhibitIds: [c] }
const distinct = {
  eventKind: 'urn:event:read', scopeId: 'urn:scope:reads', window,
  identityRule: 'urn:rule:namespace-and-occurrence', countClaim: 'urn:claim:one', target: 1,
  coverage: { complete: true, sourceIds: [sourceId], exhibitIds: [scope] },
  observations: [first, copy], lowerBound: 1, exactCount: 1
}
const partial = { ...distinct.coverage, complete: false }
const assertionId = 'urn:assertion:8'
const sourceRecord = first.recordId, derivedRecord = copy.recordId
const derivation = { kind: 'derivation', assertionId, path: [sourceRecord, 'urn:r:forward', derivedRecord], exhibitIds: [a, b] }
const independent = { kind: 'independent', assertionId, recordId: derivedRecord, originRecord: 'urn:r:other', exhibitIds: [c] }
const lineage = { sourceRecord, derivedRecord, assertionId, assertion: 'A read occurred.', traces: [derivation] }
const population = { populationId: 'urn:population:1', disposition: 'urn:test:present', sourceId, window }
const member = { ...population, memberId: 'urn:member:1', status: 'positive', sampledAt: at, exhibitIds: [a] }
const positive = { memberId: member.memberId, sourceId, status: 'positive', answer: 'yes', sampledAt: at, exhibitIds: [a] }
const negative = { ...positive, memberId: 'urn:member:2', status: 'explicit-negative', answer: 'no', exhibitIds: [b] }
const silent = { memberId: negative.memberId, sourceId, answer: 'unknown', status: 'silent', collection: window, exhibitIds: [c] }
const manifest = { complete: true, memberIds: [positive.memberId, negative.memberId], exhibitIds: [scope] }
const inventory = { ...population, inclusionRule: 'urn:rule:enrolled', manifest, members: [positive, negative] }
const transfer = { transferId: 'urn:xfer:1', fromParty: 'urn:person:1', toParty: 'urn:person:2' }
const serialId = 'urn:serial:123'
const handoff = { ...transfer, kind: 'handoff', serialId, transferTime: at, collection: window, exhibitIds: [a] }
const contradiction = { ...transfer, kind: 'contradiction', serialId, transferTime: at, exhibitIds: [b] }
const custody = { ...transfer, assetId: 'urn:asset:1', window, hardware: { serialId, exhibitIds: [scope] }, facts: [handoff] }

export const examples = {
  distinct: {
    yes: distinct,
    no: { ...distinct, coverage: partial, observations: [first, copy, other], lowerBound: 2, exactCount: null },
    unknown: { ...distinct, coverage: partial, exactCount: null }
  },
  lineage: {
    yes: lineage,
    no: { ...lineage, traces: [independent] },
    unknown: { ...lineage, traces: [{ kind: 'similarity', assertionId, reason: 'Identical text', exhibitIds: [b] }] }
  },
  member: {
    yes: member,
    no: { ...member, status: 'explicit-negative' },
    unknown: { ...population, memberId: member.memberId, status: 'silent', collection: window, exhibitIds: [c] }
  },
  inventory: {
    yes: inventory,
    no: { ...inventory, manifest: { ...manifest, memberIds: [...manifest.memberIds, positive.memberId] } },
    unknown: { ...inventory, members: [positive, silent] }
  },
  custody: {
    yes: custody,
    no: { ...custody, facts: [contradiction] },
    unknown: { ...transfer, assetId: custody.assetId, window, facts: [
      { kind: 'assignment', detail: 'Only the account changed.', exhibitIds: [a] },
      { kind: 'tag-elsewhere', detail: 'Location refers to a tag only.', exhibitIds: [b] }
    ] }
  }
}

// Each valid finding supports exactly one answer. An invalid finding supports none.
function check(q, expected, result, refs = exhibitIds) {
  for (const answer of ['yes', 'no', 'unknown']) {
    const actual = checkResult(q, answer, result, refs)
    if (answer === expected) assert.deepEqual(actual, { status: 'pass', reasons: [] })
    else {
      assert.equal(actual.status, 'review', q + ' incorrectly accepted ' + answer)
      assert.ok(actual.reasons.length && actual.reasons.every(text => typeof text === 'string' && text))
    }
  }
}

if (import.meta.main) {
  for (const [q, cases] of Object.entries(examples)) {
    test(q + ' supports all three evidence-backed answers', () => {
      for (const [answer, result] of Object.entries(cases)) {
        check(q, answer, result)
        check(q, null, result, ['urn:ex:unrelated'])
      }
    })
  }

  test('distinct groups repeat observations, preserves transitive derivations, and separates namespaces', () => {
    const repeated = { ...first, recordId: 'urn:r:d', exhibitIds: [b] }
    const forwarded = { ...copy, copyOf: copy.recordId, recordId: 'urn:r:e', exhibitIds: [c] }
    check('distinct', 'yes', { ...distinct, observations: [forwarded, copy, first, repeated] })
    check('distinct', null, { ...distinct, observations: [first, copy], lowerBound: 2 })
    check('distinct', null, { ...distinct, observations: [first, other] })
    check('distinct', null, { ...distinct, observations: [first, { ...copy, occurrenceId: '9' }] })
    check('distinct', null, { ...distinct, observations: [{ ...first, namespace: '' }] })
    check('distinct', null, { ...distinct, observations: [{ ...first, copyOf: copy.recordId }, copy] })
    check('distinct', null, { ...distinct, observations: [copy] })
    check('distinct', null, { ...distinct, observations: [forwarded, { ...copy, copyOf: forwarded.recordId }] })
    check('distinct', null, { ...distinct, observations: [first, first] })
    check('distinct', null, { ...distinct, observations: [{ ...first, sourceId: 'urn:other' }] })
  })

  test('distinct preserves a lower bound when coverage or identity remains open', () => {
    const unresolved = { kind: 'unresolved', sourceId, recordId: 'urn:r:x', reason: 'May be a replay', exhibitIds: [c] }
    const ambiguous = { ...distinct, observations: [first, unresolved], exactCount: null }
    check('distinct', 'unknown', ambiguous)
    check('distinct', 'unknown', { ...ambiguous, target: 2 })
    check('distinct', 'no', { ...ambiguous, target: 0 })
    check('distinct', null, { ...ambiguous, exactCount: 1 })
    check('distinct', null, { ...distinct, coverage: partial })
    check('distinct', 'no', { ...distinct, target: 2 })
    check('distinct', 'yes', { ...distinct, target: 0, lowerBound: 0, exactCount: 0, observations: [] })
    check('distinct', null, { ...distinct, target: -1 })
  })

  test('lineage requires this assertion, connected records and positive origin evidence', () => {
    for (const trace of [
      { ...derivation, assertionId: 'urn:other' },
      { ...derivation, path: [derivedRecord, sourceRecord] },
      { ...derivation, path: [sourceRecord, sourceRecord, derivedRecord] },
      { ...independent, recordId: 'urn:other' },
      { ...independent, originRecord: sourceRecord }
    ]) check('lineage', null, { ...lineage, traces: [trace] })
    check('lineage', 'unknown', { ...lineage, traces: [derivation, independent] })
    check('lineage', 'unknown', { ...lineage, traces: [{ kind: 'timing', assertionId, reason: 'Adjacent times', exhibitIds: [b] }] })
  })

  test('failed, stale, silent and conflicted findings remain unknown', () => {
    for (const status of ['failed', 'silent', 'stale', 'conflict', 'unresolved']) {
      check('member', 'unknown', { ...member, status })
      check('inventory', 'unknown', { ...inventory, members: [positive, { ...silent, status }] })
      check('inventory', null, { ...inventory, members: [positive, { ...silent, status, answer: 'no' }] })
    }
    const sampledAt = '2026-11-30T01:00:00Z'
    check('member', 'unknown', { ...member, status: 'stale', sampledAt })
    check('member', null, { ...member, sampledAt })
    check('member', null, { ...member, sampledAt: '2026-02-30T10:00:00Z', status: 'stale' })
    check('member', null, { ...member, sampledAt: undefined })
    check('member', null, { ...member, collection: window })
    check('member', null, { ...member, window: { ...window, end: sampledAt } })
    check('member', 'yes', { ...member, sampledAt: '2026-12-01T04:30:00-06:00' })
  })

  test('negative omission requires a scoped complete list', () => {
    const completeList = { complete: true, populationId: population.populationId, disposition: population.disposition, sourceId, exhibitIds: [b] }
    const omitted = { ...member, status: 'omitted', completeList }
    check('member', 'no', omitted)
    check('member', null, { ...omitted, completeList: { ...completeList, disposition: 'urn:other' } })
    check('member', null, { ...omitted, completeList: { ...completeList, complete: false } })
    check('member', null, omitted, [a])
  })

  test('inventory distinguishes unresolved coverage, missing evidence, and demonstrated roster defects', () => {
    check('inventory', 'unknown', { ...inventory, manifest: { ...manifest, complete: false } })
    check('inventory', 'no', { ...inventory, manifest: { ...manifest, omissions: [{ memberId: 'urn:member:3', exhibitIds: [c] }] } })
    check('inventory', 'no', { ...inventory, members: [positive, negative, { ...negative, memberId: positive.memberId }] })
    check('inventory', null, { ...inventory, members: [positive] })
    check('inventory', null, { ...inventory, members: [positive, positive] })
    check('inventory', null, { ...inventory, members: [positive, { ...negative, memberId: 'urn:other' }] })
    check('inventory', null, inventory, [scope, a])
    check('inventory', null, { ...inventory, manifest: { ...manifest, exhibitIds: [] } })
  })

  test('custody binds both parties, this transfer, the physical item and a contemporaneous record', () => {
    for (const patch of [
      { transferId: 'urn:other' }, { fromParty: 'urn:other' }, { toParty: 'urn:other' },
      { serialId: 'urn:other' }, { transferTime: '2026-12-01T11:00:01Z' },
      { collection: { ...window, start: '2026-12-01T10:31:00Z' } },
      { collection: { ...window, end: '2027-12-01T10:31:00Z' } }
    ]) check('custody', null, { ...custody, facts: [{ ...handoff, ...patch }] })
    check('custody', 'unknown', { ...custody, facts: [handoff, contradiction] })
    check('custody', 'yes', { ...custody, facts: [{ ...contradiction, kind: 'witnessed', witnessId: 'urn:witness:1' }] })
    const exclusion = { ...transfer, serialId, kind: 'exclusion', complete: true, window, exhibitIds: [b] }
    check('custody', 'no', { ...custody, facts: [exclusion] })
    check('custody', null, { ...custody, facts: [{ ...exclusion, complete: false }] })
  })

  test('custody needs a unique, time-bound tag history', () => {
    const tagId = 'urn:tag:1'
    const tagged = { ...transfer, kind: 'handoff', tagId, transferTime: at, collection: window, exhibitIds: [a] }
    const binding = { tagId, serialId, window, exhibitIds: [b] }
    const withHistory = tagHistory => ({ ...custody, hardware: { ...custody.hardware, tagHistory }, facts: [tagged] })
    check('custody', 'unknown', withHistory([]))
    check('custody', 'unknown', withHistory([{ ...binding, serialId: 'urn:other' }]))
    check('custody', 'unknown', withHistory([binding, { ...binding, serialId: 'urn:other' }]))
    check('custody', 'unknown', withHistory([{ ...binding, window: { ...window, end: window.start } }]))
    check('custody', 'yes', withHistory([binding]))
    check('custody', null, withHistory([binding]), [scope, a])
  })

  test('malformed results and answers fail closed', () => {
    check('other', null, {})
    check('member', null, null)
    check('member', null, { ...member, exhibitIds: [] })
    check('member', null, { ...member, unverifiedFact: true })
    check('member', null, member, [])
    assert.equal(checkResult('member', 'maybe', member, exhibitIds).status, 'review')
  })

  test('each individual fact requires an active direct citation, even when other facts are cited', () => {
    function visit(q, result, row) {
      if (!row || typeof row !== 'object') return
      if ('exhibitIds' in row) {
        const refs = row.exhibitIds
        delete row.exhibitIds
        check(q, null, result)
        row.exhibitIds = [...refs, 'urn:ex:inactive']
        check(q, null, result)
        row.exhibitIds = refs
      }
      for (const child of Object.values(row)) visit(q, result, child)
    }
    for (const [q, cases] of Object.entries(examples)) {
      for (const result of Object.values(structuredClone(cases))) visit(q, result, result)
    }
  })
}
