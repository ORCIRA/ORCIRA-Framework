// Study the boundary between a valid case, a changed history and correct judgment.
import { readFile } from 'node:fs/promises';
import assert from 'node:assert/strict';
import { parseBundle, validateBundle } from '../../../core/v0.1.0-draft.1/index.mjs';

const paths = {
  cloud: '../../../examples/investigations/v1/cloud-review.bundle.json',
  a: '../../../core/v0.1.0-draft.1/examples/case-a.bundle.json'
};
const cases = {};
for (const [id, path] of Object.entries(paths)) {
  const source = parseBundle(await readFile(new URL(path, import.meta.url), 'utf8'));
  assert.equal((await validateBundle(source)).status, 'pass');
  cases[id] = source;
}

const tests = [
  ['cloud', 'Swap the targets of two selected routes', entries => {
    const [a, b] = entries.find(e => e.selections?.length === 2).selections;
    [a.targetInstanceId, b.targetInstanceId] = [b.targetInstanceId, a.targetInstanceId];
  }],
  ['cloud', 'Delete the reason for an unknown assessment', entries => {
    delete entries.find(e => e.outcome === 'unknown').unknownReasons;
  }],
  ['cloud', 'Replace a definition digest on an instance', entries => {
    entries.find(e => e.type === 'QuestionInstance').definitionRef.sha256 = '0'.repeat(64);
  }],
  ['cloud', 'Change the policy version in place', entries => {
    entries.find(e => e.type === 'PolicyReference').version = '2.0';
  }],
  ['cloud', 'Replace a rationale with an uninformative sentence', entries => {
    entries.find(e => e.outcome === 'yes').rationale = 'Looks right to me.';
  }],
  ['a', 'Remove the link to the earlier assessment', entries => {
    delete entries.find(e => e.type === 'Assessment' && e.supersedes).supersedes;
  }]
];
const checks = [];
for (const [id, change, mutate] of tests) {
  const bundle = structuredClone(cases[id]);
  mutate(bundle.record.entries);
  const results = {};
  for (const [label, options] of [['alone', {}], ['withOriginal', { previousRecords: [cases[id].record] }]]) {
    const { status, checks } = await validateBundle(bundle, options);
    results[label] = { status, failedRequirements: [...new Set(checks.filter(c => c.status === 'fail').map(c => c.requirement))] };
  }
  checks.push({ id, change, ...results });
}
console.log(JSON.stringify(checks, null, 2));
