import {checkStatement} from '../v15/statement.mjs';
// Check scoped assertions after exchange and composition validation. A stored
// identifier can name a local observation; it need not be a product session.
import {isDeepStrictEqual as equal} from 'node:util';
import {checkTypedEvidence,differentMaterial,instant} from '../v8/evidence.mjs';
import {checkRoutes,matchingAssessment} from './routing.mjs';

import {verifyFacts as verifyExistingFacts} from '../v10/evidence.mjs';
import {checkMeasure} from '../v11/measures.mjs';

const measures=new Set(['entity-count','exceeds','field-present','partition']);
// These earlier profiles are already handled by checkTypedEvidence. Every
// other declared profile needs both a visit-bound result and a facts check.
const inherited=new Set(['member','lineage','distinct','custody','asset-use']);

export function verifyFacts(key,answer,b,window,facts,refs){
  if(key==='statement')return checkStatement(answer,b,window,facts,refs);
  const verify=measures.has(key)?checkMeasure:verifyExistingFacts;
  return verify(key,answer,b,window,facts,refs);
}

const roles={yes:'supports',no:'contradicts',unknown:'context'};
const text=s=>typeof s==='string'&&!!s.trim();
const fail=message=>({status:'review',reasons:[message]});

export function checkEvidence(graph,record,plan){
  const route=checkRoutes(graph,record,plan);
  if(route.status!=='pass')return route;
  const typed=checkTypedEvidence(record,plan);
  if(typed.status!=='pass')return typed;

  const profiles=new Map(graph.questions.filter(q=>q.metadata.resultProfile&&!inherited.has(q.metadata.resultProfile))
    .map(q=>[q.id,q.metadata.resultProfile]));
  const edges=new Set(graph.transitions.filter(t=>t.metadata.digitalAttribution).map(t=>t.id));
  const entries=new Map(record.entries.map(e=>[e.id,e]));
  const retired=new Set(record.entries.map(e=>e.supersedes?.entryId).filter(Boolean));
  const direct=(a,basis)=>a.inputs
    .filter(i=>i.role===roles[a.outcome]&&(!basis||i.entryId===basis))
    .flatMap(i=>entries.get(i.entryId).evidenceRefIds??[]).map(id=>entries.get(id));
  for(const answer of record.entries){
    if(answer.type!=='Assessment'||retired.has(answer.id))continue;
    const target=entries.get(answer.targetInstanceId);
    const req=plan.visits[target.id],lead=req.lead;
    const key=profiles.get(target.questionId);
    if(key){
      const result=answer.metadata?.result,refs=direct(answer);
      const exhibits=refs.map(e=>e.metadata.exhibitId);
      if(!result||!text(result.basis)||!equal(Object.keys(result).sort(),['basis','bindings','exhibitIds','facts','window'])||
         !equal(result.bindings,target.subjectBindings)||!equal(result.window,target.timeContext)||
         !equal(result.exhibitIds,exhibits)||!equal(req.result,result)||
         !verifyFacts(key,answer.outcome,target.subjectBindings,target.timeContext,result.facts,refs))
        return fail('Missing, inconsistent or unbound observation for '+key);
    }
    if(!edges.has(lead?.edge))continue;

    const prior=entries.get(lead.from),source=entries.get(prior.targetInstanceId);
    const event={...source.metadata.context.digitalOperation,eventId:source.metadata.eventId};
    const selected={...event,kind:'operation',bindings:source.subjectBindings};
    // Anchor both the selected observation and the original matching record.
    // A context annotation alone cannot supply the operation's identity.
    const confirms=ref=>{
      const m=ref.metadata;
      return text(m.exhibitId)&&text(m.validationRef)&&m.recordId===source.metadata.recordId&&
        m.sourceFamily===source.metadata.sourceFamily&&equal(m.operationEvidence,selected);
    };
    const proof=entries.get(matchingAssessment(graph,source,plan));
    const operation=direct(prior,lead.basis).filter(confirms);
    if(!operation.length||(proof&&!direct(proof).some(confirms)))
      return fail('Selected event is not bound to direct evidence of this operation');
    if(source.questionId.endsWith(':commit')&&
        !operation.some(ref=>prior.metadata.result.exhibitIds.includes(ref.metadata.exhibitId)))
      return fail('The commitment did not cite this operation');

    // An unresolved answer already has an evidence-bound pause. A statement
    // about a person or an unattended execution needs its own positive record.
    if(answer.outcome==='unknown')continue;
    const r=answer.metadata.result;
    if(instant(r.observedAt)!==instant(event.observedAt))
      return fail('Operator evidence concerns a different operation time');
    if(answer.outcome==='yes'&&r.personId===source.subjectBindings.principalId)
      return fail('An account identifier cannot stand in for personal identification');
    const specific={...event,kind:r.status,...(answer.outcome==='yes'?{personId:r.personId}:{executionId:r.executionId})};
    const originals=[...direct(prior),...(proof?direct(proof):[])];
    // The inherited result rules check two independent origins for a person.
    // Also bind every direct attribution exhibit to the same person/execution
    // and prevent counting a re-labelled action log among those origins.
    for(const ref of direct(answer)){
      if(!equal(ref.metadata.operationEvidence,specific)||
          !text(ref.metadata.recordId)||!text(ref.metadata.exhibitId)||
          originals.some(p=>!differentMaterial(ref,p)||ref.metadata.recordId===p.metadata.recordId))
        return fail('Attribution needs distinct operation-specific evidence');
    }
  }
  return typed;
}
