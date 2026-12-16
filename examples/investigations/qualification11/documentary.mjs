// Offline checks of statements about the supplied tables, never the underlying events.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync, writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [core, input, output] = process.argv.slice(2);
const {checkMeasure} = await import(pathToFileURL(resolve(core, 'measures.mjs')));
const data = JSON.parse(readFileSync(resolve(input, 'facts.json'), 'utf8'));
assert.deepEqual([data.guide.length, data.nist.length, data.vcdb.length], [10000, 186, 2500]);

// The API needs a bounded interval. This fixture clock belongs to the test only.
const window = {status:'bounded', start:'2000-01-01T00:00:00Z', end:'2000-01-01T00:00:01Z'};
const unresolved = {status:'unresolved'};
function integer(text) {
  assert.match(text, /^(0|[1-9]\d*)$/);
  const n = Number(text);
  assert(Number.isSafeInteger(n));
  return n;
}
function series(key, question) {
  return {key, question, n:0, yes:0, no:0, unknown:0, controls:{}};
}
function check(series, bindings, facts, expected) {
  const exhibitId = bindings.subject;
  const refs = [{type:'EvidenceReference', metadata:{exhibitId}}];
  function verify(answer, evidence, wanted) {
    assert.equal(checkMeasure(series.key, answer, bindings, window, evidence, refs),
      wanted, exhibitId+' / '+answer);
  }
  for (const answer of ['yes', 'no', 'unknown']) verify(answer, facts, answer === expected);
  series[expected]++;
  series.n++;
  return verify;
}
function comparison(series, subject, unit, left, right, a, b, expected) {
  const scope = {subject, unitId:'urn:unit:'+unit, populationId:subject+':scope'};
  const bindings = {...scope, leftMetricId:'urn:metric:'+left, rightMetricId:'urn:metric:'+right};
  function metric(metricId, value) {
    return {...scope, metricId, window, exhibitIds:[subject], scale:1, denominator:1, lower:value, upper:value};
  }
  const facts = expected === 'unknown' ? unresolved :
    {left:metric(bindings.leftMetricId, a), right:metric(bindings.rightMetricId, b)};
  return {facts, verify:check(series, bindings, facts, expected)};
}

const guide = series('exceeds', 'Does this incident group list more than one alert group?');
guide.controls = {wrongUnitRejected:0, changedAnswersIfRowsCounted:0, mislabeledChangedAnswersAccepted:0, projectionRejected:0, projectionMatched:0};
for (const [i, row] of data.guide.entries()) {
  assert.equal(row.ordinal, String(i+1));
  const alerts = integer(row.alerts), rows = integer(row.rows);
  assert(0 < alerts && alerts <= rows);
  // Recompute the alert count from the separate per-alert projection in the harness.
  const agrees = metric => metric.metricId === 'urn:metric:alerts' &&
    metric.lower === data.counts[row.ordinal] && metric.upper === data.counts[row.ordinal];
  const answer = alerts > 1 ? 'yes' : 'no';
  const {facts, verify} = comparison(guide, 'urn:guide:'+row.ordinal, 'alert-groups',
    'alerts', 'one', alerts, 1, answer);
  assert(agrees(facts.left));
  guide.controls.projectionMatched++;
  const substituted = {...facts.left, lower:rows, upper:rows};
  const alternate = rows > 1 ? 'yes' : 'no';
  verify(alternate, {...facts, left:{...substituted, unitId:'urn:unit:rows'}}, false);
  guide.controls.wrongUnitRejected++;
  if (alternate !== answer) {
    guide.controls.changedAnswersIfRowsCounted++;
    // A deliberately false attestation still passes if the unit and metric labels lie.
    verify(alternate, {...facts, left:substituted}, true);
    guide.controls.mislabeledChangedAnswersAccepted++;
    assert(!agrees(substituted));
    guide.controls.projectionRejected++;
  }
}

const nist = series('exceeds', 'Does the reference length exceed the sum of the listed fragment lengths?');
nist.controls = {overlapBothRejected:0, unresolvedBothRejected:0};
nist.equalLength = 0;
nist.missingLabel = 0;
nist.flaggedWithLabel = 0;
const units = new Set();
for (const row of data.nist) {
  assert(row.unit_id && !units.has(row.unit_id));
  units.add(row.unit_id);
  const subject = 'urn:nist:'+encodeURIComponent(row.unit_id);
  const reference = integer(row.reference_bytes);
  assert(['yes','no'].includes(row.label_present));
  assert.equal(typeof row.limitation, 'string');
  if (row.limitation || row.label_present === 'no') {
    comparison(nist, subject, 'bytes', 'reference', 'fragments', null, null, 'unknown');
    nist.controls.unresolvedBothRejected++;
    if (row.label_present === 'no') nist.missingLabel++;
    else nist.flaggedWithLabel++;
    assert.equal(row.expected, 'unknown');
    continue;
  }
  const sum = row.fragment_bytes.split('|').map(integer).reduce((a,b)=>a+b, 0);
  assert.equal(sum, integer(row.observed_bytes));
  const {facts, verify} = comparison(nist, subject, 'bytes', 'reference', 'fragments',
    reference, sum, reference > sum ? 'yes' : 'no');
  if (reference === sum) nist.equalLength++;
  // Widen one bound across the other point. Neither definite answer is now justified.
  const overlap = {...facts, right:{...facts.right, lower:Math.min(sum, reference-1), upper:Math.max(sum, reference+1)}};
  verify('yes', overlap, false);
  verify('no', overlap, false);
  nist.controls.overlapBothRejected++;
  // Archived equality labels are a consistency check only, never inputs to the measure.
  assert.equal(row.expected, sum === reference ? 'yes' : 'no');
  assert.equal(row.delta_bytes, String(sum-reference));
}

const vcdb = series('field-present', 'Is the stored count_field indicator cell populated in this sample row?');
vcdb.controls = {otherRevisionRejected:0, blankCompleteAbsent:0, blankIncompleteBothRejected:0};
vcdb.falseCells = 0;
const cells = data.vcdb.map(row=>[row.case, row.count_field]);
const revisionId = 'urn:sha256:'+createHash('sha256').update(JSON.stringify(cells)).digest('hex');
for (const [i, [id, flag]] of cells.entries()) {
  assert.equal(id, String(i+1));
  assert(['True','False'].includes(flag));
  const subject = 'urn:vcdb:'+id;
  const bindings = {subject, artifactId:'urn:vcdb:projection', revisionId, fieldId:'urn:field:count_field'};
  const common = {...bindings, window, exhibitIds:[subject]};
  const coverage = {...common, source:'stored', verified:true, complete:true, fieldCount:1};
  const field = {...common, rowId:subject+':cell', observedAt:window.start, value:flag==='True'};
  const verify = check(vcdb, bindings, {coverage, fields:[field]}, 'yes');
  if (!field.value) vcdb.falseCells++;
  verify('yes', {coverage, fields:[{...field, revisionId:'urn:revision:other'}]}, false);
  vcdb.controls.otherRevisionRejected++;
  const fields = [{...field, value:' '}];
  verify('no', {coverage, fields}, true);
  vcdb.controls.blankCompleteAbsent++;
  const incomplete = {coverage:{...coverage, complete:false}, fields};
  verify('yes', incomplete, false);
  verify('no', incomplete, false);
  vcdb.controls.blankIncompleteBothRejected++;
}
const result = {scope:'Local table facts only. Synthetic clock. Controls are separate perturbations.', guide, nist, vcdb};
writeFileSync(output, JSON.stringify(result, null, 2)+'\n');
