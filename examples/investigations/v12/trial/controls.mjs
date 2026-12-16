import {graph,questions,short} from '../fixtures.mjs';
import {digest,validateInvestigation} from '../validate.mjs';
import {reviewRevision} from '../revisions.mjs';
import {commitment,reviewFindings,questionsDue} from '../findings.mjs';
import {example,source,occurrence} from './examples.mjs';
import {pair,correct,note,pins} from './revision-fixtures.mjs';
import {join} from 'node:path';
import {writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';

const out=process.argv[2];
const inspect=d=>reviewFindings(d,commitment(d.manifest));
const results={pin:digest,scope:'Constructed controls only',scopeChanges:0,incompleteScopes:0,
  acceptedDirect:0,omissionsPassingBase:0,omissionsCaught:0,retained:0,reassessments:0,unaffected:0,missedRechecksBlocked:0,
  qualifications:0};
const window=Object.values(example().manifest.events[2].scopes)[0].window;
for(const [id,q] of questions){
  const fields=Object.keys(q.parameters).filter(k=>k!=='window');
  const scope={eventId:'urn:event:x',window,bindings:Object.fromEntries(fields.map(k=>[k,'urn:test:'+k]))};
  const item={id:'q',kind:'question',questionId:id,reason:'Material to the reported event',sources:['a'],scopes:{[id]:scope}};
  const manifest={pin:digest,investigationId:'s',events:[source('a',[],'alert'),item]};
  const next=structuredClone(item);
  next.id='later';
  manifest.events.push(next);
  assert.equal(questionsDue(manifest).length,1);
  for(const field of fields){
    delete next.scopes[id].bindings[field];
    assert.throws(()=>questionsDue(manifest),/subject bindings/);
    results.incompleteScopes++;
    next.scopes[id].bindings[field]='urn:other';
    assert.equal(questionsDue(manifest).length,2);
    results.scopeChanges++;
    next.scopes[id]=structuredClone(scope);
  }
  for(const change of [x=>x.eventId+='-2',x=>x.window.end='2026-01-02T00:00:00Z']){
    change(next.scopes[id]);
    assert.equal(questionsDue(manifest).length,2);
    results.scopeChanges++;
    next.scopes[id]=structuredClone(scope);
  }
}
const matrix=[];
for(const rule of graph.metadata.investigationRequirements.materialOccurrence){
  const edge=graph.transitions.find(e=>e.id===rule.edge);
  const d=occurrence(edge,edge.guardOutcome,false);
  const base=await validateInvestigation(d.record,d.plan);
  const checked=await inspect(d);
  assert.equal(base.status,'pass');
  assert.equal(checked.status,'review');
  assert.equal(checked.missing[0].scope.questionId,edge.targetQuestionId);
  results.omissionsPassingBase++;
  results.omissionsCaught++;
  for(const answer of ['yes','no','unknown']){
    const full=occurrence(edge,edge.guardOutcome,true,answer);
    const verdict=await inspect(full);
    assert.equal(verdict.status,'accounted');
    results.acceptedDirect++;
    const check=verdict.occurrences[0];
    assert.equal(check.requiresFurtherEvidence,answer!=='yes');
    matrix.push({test:short(edge.sourceQuestionId),match:edge.guardOutcome,followUp:short(edge.targetQuestionId),
      answer,limit:check.limit,blockedWhenOmitted:checked.status==='review'});
  }
}
const phases=[];
for(const joined of [true,false]){
  const a=pair(joined);
  for(const ids of [['E0'],['E1'],['E0','E1']]){
    let before=a;
    for(let phase=1;phase<=2;phase++){
      const old=ids.map(v=>phase===1?v:v+'-new');
      const after=correct(before,old);
      const notes=before.report.filter((v,i)=>ids.includes('E'+i)||(joined&&i===1)).map(note);
      const anchors=pins(before,after);
      const r=await reviewRevision(before,after,notes,anchors);
      assert.equal(r.status,'linked');
      assert.equal(r.reassessed.length,notes.length);
      results.reassessments+=r.reassessed.length;
      results.retained+=r.reassessed.filter(v=>v.retainedAnswer).length;
      results.unaffected+=r.unaffected.length;
      for(const omit of notes){
        const reject=await reviewRevision(before,after,notes.filter(n=>n!==omit),anchors);
        assert.equal(reject.status,'review');
        assert.match(reject.reasons[0],/unchanged answer/);
        results.missedRechecksBlocked++;
      }
      if(joined&&ids.join()==='E0')phases.push({previous:phase===1?before:undefined,after,anchors,notes,receipt:r});
      before=after;
    }
  }
}
for(const [name,data] of Object.entries({controls:results,occurrences:matrix,revisions:phases}))
  writeFileSync(join(out,name+'.json'),JSON.stringify(data,null,2)+'\n');
console.log(results);
