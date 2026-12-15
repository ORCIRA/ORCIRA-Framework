// Run with Node 24+ from any directory: node exchange.mjs ROOT OUTPUT [CORE].
// Record construction follows examples/investigations/build-cases.mjs.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const root = resolve(process.argv[2] || process.cwd());
const output = resolve(process.argv[3]);
const load = file => import(pathToFileURL(join(root, file)));
const { validateBundle } = await load('core/v0.1.0-draft.1/index.mjs');
const { checkComposition } = await load('examples/investigations/v2/composition.mjs');
const content = readFileSync(process.argv[4] || join(root, 'examples/investigations/v3/core.definition.json'), 'utf8');
const core = JSON.parse(content);
const pin = {
  id: core.id, version: core.version, artifact: 'core.definition.json',
  sha256: createHash('sha256').update(content).digest('hex'),
};
const questions = new Map(core.questions.map(q => [q.id.split(':').at(-1), q]));
// Optional independent exercise batches supply every question, parent and binding.
const independent = process.argv[6] === '--traces';
const cases = independent ? JSON.parse(readFileSync(process.argv[5], 'utf8')) : ['mail', 'identity', 'cloud', 'endpoint', 'services']
  .flatMap(name => JSON.parse(readFileSync(process.argv[5] ? join(process.argv[5], name + '.json') : new URL(name + '.json', import.meta.url))));
if (independent) {
  assert.equal(new Set(cases.map(c => c.id)).size,cases.length);
  for (const c of cases) assert(/^(?:[a-z]+-[A-Z]|level-(?:0[1-9][0-9]|00[1-9]|100))$/.test(c.id));
} else assert.deepEqual(cases.map(c => c.id), Array.from({ length: 20 }, (_, i) => String(i + 1).padStart(2, '0')));

// One case can have several independent subject contexts. Reuse identifiers
// within a case, never the parent question's answer or observation.
const mail = (messageId, mailboxId) => ({ messageId, mailboxId });
const processOn = (processId, hostId) => ({ processId, hostId });
const fileOn = (fileId, systemId) => ({ fileId, systemId });
const flow = (communicationId, sourceEndpoint, destinationEndpoint) =>
  ({ communicationId, sourceEndpoint, destinationEndpoint });
const identity = (principalId, identityAction) => ({ principalId, identityAction });
const change = (tenantId, resourceId, operationId) => ({ tenantId, resourceId, operationId });
const request = (applicationId, requestId) => ({ applicationId, requestId });
const approve = (subject, activity, approvalSource) => ({ approval: subject, activity, approvalSource });
const bounds = {
  '01': { ...mail('M01','B01'), ...fileOn('F01','H01'), ...processOn('P01','H01'),
    ...flow('C01','H01','D01'), bytes:'F01', attachmentId:'A01', plan:'H01' },
  '02': { ...mail('M02','B02'), ...identity('U02','sign in to AP02') },
  '03': { ...mail('M03','B03'), ...identity('U03','mail sign-in S03'), controller:'S03' },
  '04': { ...identity('U04','mail sign-in S04'), ...mail('M04','B04'), controller:'S04',
    'mail-rule':'R04 revision 1 on B04', sessionId:'S04', contentId:'M04', delivery:'D04',
    ...approve('B04','create R04 revision 1 for D04','CR04'), plan:'R04 revision 1 on B04' },
  '05': { ...identity('T05/U05','successful sign-in E05 to F05 issuing S05'), controller:'S05' },
  '06': { ...identity('T06/U06','successful sign-in to B06'), ...request('B06','R66') },
  '07': { ...identity('T07/G07','E07 grant role A07 to U07 on P07'), ...change('T07','P07','O07'),
    ...approve('T07/U07','O07 grant A07 on P07','C07'), plan:'T07/U07 role A07 on P07' },
  '08': { ...identity('T08/C08','successful sign-in to P08') },
  '09': { ...change('Alder','A9','P9'), receipt:'L9', production:'A9', ...approve('A9','P9','C9') },
  '10': { ...identity('Birch/W10','sign in for J10'), ...flow('F10','N10','X10'), controller:'J10',
    objectId:'Birch/O10 v4', accessContext:'Birch/W10 run J10', contentId:'D10', delivery:'X10',
    ...approve('Birch/W10','read Birch/O10 v4','T10'), plan:'Birch/W10' },
  '11': { ...change('Cedar','Atlas11','C11'), ...request('Docs11','R11'),
    ...identity('Cedar/Atlas11','service sign-in J11'), objectId:'F11', accessContext:'Cedar/Atlas11 J11 R11',
    ...approve('Atlas11','C11 consent G11','Cedar review register') },
  '12': { ...change('Delta','L12','C12') },
  '13': { ...processOn('P13','FS3') },
  '14': { ...fileOn('F14','L14'), ...processOn('P14','L14') },
  '15': { ...fileOn('F15','D15'), ...processOn('P15','D15') },
  '16': { ...processOn('P16','W16'), ...fileOn('F16','V16') },
  '17': { ...request('P17','R17'), ...identity('E17','sign-in S17 to P17'), controller:'S17' },
  '18': { ...request('C18','R18') },
  '19': { ...flow('F19','H19','D19'), ...processOn('P19','H19'), contentId:'B19', delivery:'D19' },
  '20': { ...flow('F20','V20','H20'), ...identity('A20','supplier sign-in S20'),
    ...approve('H20','V20 support connection F20','R20'), controller:'S20', plan:'S20 on H20' },
};

function bindings(c, step, q) {
  const fields = Object.keys(q.parameters).filter(k => k !== 'window');
  const labels = { ...bounds[c.id], handoff: 'Case ' + c.id };
  if (c.id === '06' && ['Q157','Q171','Q304','Q361'].includes(step.q))
    labels.identityAction = 'reject prompts P61 to P66 for B06';
  if (c.id === '13' && ['Q505','Q579'].includes(step.q)) labels.processId = 'S13';
  const overrides = step.bindings || {};
  if (independent) assert.deepEqual(Object.keys(overrides).sort(), [...fields].sort());
  for (const k of Object.keys(overrides)) assert(fields.includes(k), 'Undeclared binding ' + k);
  Object.assign(labels, overrides);
  const primary = ['messageId','fileId','processId','communicationId','principalId','resourceId','requestId','objectId']
    .find(k => fields.includes(k));
  labels.subject ??= labels[step.q] ?? labels[primary];
  const subjectBindings = {}, subjectLabels = {};
  for (const k of fields) {
    const label = labels[k];
    assert(typeof label === 'string' && label.trim(), 'Missing ' + c.id + ' ' + step.q + '.' + k);
    const uri = label.startsWith('urn:') ? label : 'urn:orcira:synthetic:' + c.id + ':' + encodeURIComponent(label);
    subjectLabels[uri] = label;
    subjectBindings[k] = uri;
  }
  return { subjectBindings, metadata: { subjectLabels } };
}

function buildRecord(c) {
  const [ , date, start, end ] = c.scope.match(/(\d{4}-\d\d-\d\d|\d\d May),? (\d\d:\d\d)–(\d\d:\d\d) UTC/);
  const day = date.endsWith('May') ? '2026-05-' + date.slice(0, 2) : date;
  const time = t => day + 'T' + t + ':00Z';
  const window = c.interval ?? { status: 'bounded', start: time(start), end: time(end) };
  const lastTime = Math.max(Date.parse(window.end), ...c.steps.filter(s=>s.window).map(s=>Date.parse(s.window.end)));
  const id = name => 'urn:orcira:audit:' + c.id + ':' + pin.sha256 + ':' + name;
  const steps = c.steps.map((s, i) => ({ ...s, n: i + 1, question: questions.get(s.q), selections: [] }));
  for (const s of steps) {
    assert(s.question?.assessmentCriteria[s.answer], 'Unknown question or answer ' + s.q);
    assert(Number.isInteger(s.from) && s.from >= 0 && s.from < s.n);
    if (!s.from) {
      assert(core.entryQuestionIds.includes(s.question.id), 'Invalid entry ' + s.q);
      continue;
    }
    const parent = steps[s.from - 1];
    const matches = core.transitions.filter(t => t.sourceQuestionId === parent.question.id &&
      t.guardOutcome === parent.answer && t.targetQuestionId === s.question.id);
    assert.equal(matches.length, 1, c.id + ' ' + parent.q + ' ' + parent.answer + ' to ' + s.q);
    parent.selections.push({ transitionId: matches[0].id, targetInstanceId: id('instance-' + s.n) });
  }

  const entries = [], assessed = [], subjects = new Set();
  function add(type, name, fields) {
    const recordedAt = new Date(lastTime + (entries.length + 1) * 1000).toISOString();
    entries.push({ type, id: id(name), recordedAt, attribution: { actorId: id('author') }, ...fields });
    return id(name);
  }
  add('Actor', 'author', { kind:'system', label:'Synthetic case author', identityStatus:'selfDeclared' });
  for (const s of steps) {
    const { n, question, answer, evidence, from, selections } = s;
    const { subjectBindings, metadata } = bindings(c, s, question);
    if (s.resume) {
      assert(independent && !from && core.version === '4.0.0-draft.5');
      metadata.resume = {};
      for (const [key, indexes] of Object.entries(s.resume)) {
        assert(Array.isArray(indexes) && indexes.length);
        metadata.resume[key] = indexes.map(i => {
          assert(Number.isInteger(i) && i > 0 && i < n, 'Invalid resume reference');
          return assessed[i-1];
        });
      }
    }
    subjects.add(subjectBindings.subject);
    const timeContext = s.window ?? window;
    const targetInstanceId = add('QuestionInstance', 'instance-' + n, {
      definitionRef: pin, questionId: question.id, subjectBindings, timeContext, metadata,
      parameterBindings: { ...subjectBindings, window: timeContext },
      origin: from ? { kind:'transition', originDecisionId:id('decision-' + from),
        rationale:s.basis || 'Assess this selected lead on its own evidence.' } :
        { kind:'entry', rationale:n === 1 ? c.trigger : s.q === 'handoff' ? 'Account for every lead in this case.' : 'Open a separate bounded lead. ' + question.prompt },
    });
    const ref = add('EvidenceReference', 'evidence-' + n, {
      description: evidence, source: { label:c.title + ' step ' + n, provenanceStatus:'Authored fictional observation' },
      availability:'unavailable', locatorAbsentReason:'Synthetic case. No raw source records exist.',
    });
    const observation = add('Observation', 'observation-' + n, {
      statement:evidence, evidenceRefIds:[ref],
      ...(s.packetRefs || s.proof || question.metadata.assessmentEvidence === 'visit-bound' ? { metadata:{
        ...(question.metadata.assessmentEvidence === 'visit-bound' ? { examinedFor:targetInstanceId } : {}),
        ...(s.packetRefs ? { packetRefs:s.packetRefs } : {}),
        ...(s.proof ? { accounting:s.proof } : {}),
      } } : {}),
      method:'Retained scenario statement', independentlyVerified:false,
      eventTime:timeContext,
    });
    // A route records discovery. Explicit inputs identify the separate findings used in a join.
    const context = s.inputs ? s.inputs.map(i => {
      assert(Number.isInteger(i) && i > 0 && i < n, 'Invalid assessment dependency');
      return assessed[i-1];
    }) : question.metadata.archetype === 'terminal' ? assessed : from ? [id('assessment-' + from)] : [];
    const assessment = add('Assessment', 'assessment-' + n, {
      targetInstanceId, applicability:{ status:'applicable', rationale:c.scope }, outcome:answer,
      rationale:evidence, method:'Authored example applying the pinned Core criterion to the fictional observation.',
      inputs:[{ entryId:observation, role: { yes:'supports', no:'contradicts', unknown:'context' }[answer] },
        ...context.map(entryId => ({ entryId, role:'context' }))],
      ...(answer === 'unknown' ? { unknownReasons:[{ code:'insufficient', explanation:evidence }] } : {}),
    });
    assessed.push(assessment);
    const final = n === steps.length;
    add('Decision', 'decision-' + n, {
      targetInstanceId, selectedAssessmentId:assessment, selectedInputIds:final ? [...assessed] : [assessment],
      disposition:selections.length ? 'transition' : s.q === 'handoff' ? 'handoff' : 'retain',
      rationale:final ? c.conclusion : selections.length ? 'Open the selected independent leads.' : 'Retain this bounded answer.',
      ...(selections.length ? { selections } : {}),
      policyStatus:{ status:'notApplicable' }, authorityStatus:{ status:'notApplicable' },
      limitations:['Fictional observations only. No actions authorized.', ...(c.gaps || []).filter(g => g.after === n).map(g => g.why)],
    });
  }
  return {
    snapshotId:id('snapshot'), investigationId:id('investigation'), contractRef:core.contractRef,
    producer:{ label:'ORCIRA synthetic investigation review', version:core.version },
    recordedAt:entries.at(-1).recordedAt, scope:{ purpose:c.scope, subjectBoundary:[...subjects] },
    definitionReferences:[pin], dependencies:[], entries,
    completeness:{ exchangeScope:'full', meaning:'Every authored step and its references. Supply the pinned Core bytes separately. No raw evidence exists.' },
    omissions:[], losses:[], view:{ mode:'historical' },
    metadata:{ illustrative:true, caseId:c.id, title:c.title, trigger:c.trigger, conclusion:c.conclusion, gaps:c.gaps ?? [],
      timing:'Recording order uses a synthetic clock beginning at the end of the case window.' +
        (date.endsWith('May') ? ' The undated year for May is assigned 2026.' : '') },
  };
}

const results = [], records = new Map();
for (const c of cases) {
  const record = buildRecord(c);
  const bundle = { format:'tensor-investigation-bundle', bindingVersion:core.contractRef.bindingVersion,
    record, definitions:[{ path:pin.artifact, content }] };
  const historical = await validateBundle(bundle);
  const view = { mode:'current', selectionDecisionIds:[record.entries.at(-1).id] };
  const current = await validateBundle({ ...bundle, record:{ ...record, view } });
  for (const report of [historical, current]) assert.equal(report.status, 'pass',
    c.id + ' ' + JSON.stringify(report.checks.filter(x => x.status === 'fail').slice(0, 5)));
  checkComposition(bundle);
  records.set(c.id, JSON.stringify(record, null, 2) + '\n');
  results.push({ id:c.id, historical:historical.status, current:current.status, composition:'pass',
    roots:c.steps.filter(s => !s.from).length, steps:c.steps.length, entries:record.entries.length });
}
mkdirSync(output, { recursive:true });
for (const [id, text] of records) writeFileSync(join(output, id + '.record.json'), text);
console.log(JSON.stringify({ pin, results, validated:results.length, steps:results.reduce((n,r) => n + r.steps, 0) }));

// Counterfactual entry probes use the same observation, only a different start.
// Keep them out of the twenty trajectories and the published coverage totals.
if (!independent && core.version === '3.1.0-review.1' && process.argv[5]) {
  const probes = [];
  for (const [caseId, q] of [['09','read'],['09','effective'],['18','service-effect']]) {
    const c = cases.find(t => t.id === caseId);
    const s = c.steps.find(t => t.q === q);
    const record = buildRecord({...c, steps:[{...s,from:0}], conclusion:s.evidence, gaps:[]});
    const bundle = {format:'tensor-investigation-bundle',bindingVersion:core.contractRef.bindingVersion,
      record, definitions:[{path:pin.artifact,content}]};
    checkComposition(bundle);
    const r = await validateBundle(bundle);
    assert.equal(r.status,'pass');
    probes.push({caseId, q, bindings:Object.keys(record.entries[1].subjectBindings), status:r.status});
  }
  writeFileSync(join(output,'entry-checks.json'),JSON.stringify(probes,null,2)+'\n');
}
