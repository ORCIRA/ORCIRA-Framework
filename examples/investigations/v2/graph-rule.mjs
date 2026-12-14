// Authoring only. Verify public bytes and a reviewed semantic fingerprint
// before resolving a portable Business rule into one pinned case question.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {directQuestion} from './response.mjs';

const digest = bytes => createHash('sha256').update(bytes).digest('hex');
function canonical(value) {
  if (Array.isArray(value)) return value.map(canonical);
  if (!value || typeof value!=='object') return value;
  return Object.fromEntries(Object.keys(value).sort().map(k=>[k,canonical(value[k])]));
}
export function questionDigest(q) {
  const {prompt,proposition,parameters,applicabilityCriteria,assessmentCriteria,evidenceRequirements} = q;
  return digest(JSON.stringify(canonical({prompt,proposition,parameters,applicabilityCriteria,assessmentCriteria,evidenceRequirements})));
}
export function bindGraphRule(rule, definition, graphBytes, criteriaBytes) {
  const {source,when}=rule;
  assert.ok(!Object.hasOwn(when,'questionId') && !Object.hasOwn(rule,'requires'),'Expected a standalone graph trigger');
  assert.equal(digest(graphBytes),source.graphSha256);
  assert.equal(digest(criteriaBytes),source.criteriaSha256);
  const graph=JSON.parse(graphBytes),criteria=JSON.parse(criteriaBytes);
  assert.equal(graph.version,source.graphVersion);
  assert.equal(criteria.graphSha256,source.graphSha256);
  const question=directQuestion(definition,source);
  const card=criteria.nodes[source.nodeId];
  assert.equal(question.prompt,graph.nodes.find(n=>n.id===source.nodeId).text);
  assert.equal(question.prompt,card.predicate);
  assert.deepEqual(question.assessmentCriteria,criteria.rules[card.rule]);
  assert.deepEqual(question.metadata.source.references,
    [{nodeId:card.nodeId,predicate:card.predicate,boundSubjectFields:card.boundSubjectFields,rule:card.rule}]);
  for (const field of card.boundSubjectFields) {
    assert.equal(question.parameters[field].required,true);
    assert.equal(question.parameters[field].bindsTo,'subject:'+field);
  }
  assert.equal(questionDigest(question),source.questionSha256,'Question meaning changed. Review the rule.');
  return {...rule,when:{...when,questionId:question.id}};
}
