import {isDeepStrictEqual as equal} from 'node:util';
import {checkPhysicalLeads} from '../v8/routing.mjs';
import {instant,within} from '../v8/evidence.mjs';

const text=s=>typeof s==='string'&&!!s.trim();
const fail=message=>({status:'review',reasons:[message]});

// Q150 and Q83 can be reached from a primary record with a separately selected
// independent match, or from the independent match itself. Use the actual proof.
export function matchingAssessment(graph,source,plan){
  if(source.questionId.endsWith(':commit'))return;
  const prior=plan.visits[source.id].lead;
  const incoming=graph.transitions.find(t=>t.id===prior.edge);
  return incoming.metadata.requiresIndependentMatch?prior.independentMatch:prior.from;
}

export function checkRoutes(graph,record,plan){
  if(graph.version!=='4.0.0-draft.8.1')return fail('Wrong Core version');
  const base=checkPhysicalLeads(graph,record,plan);
  if(base.status!=='pass')return base;
  const edges=new Set(graph.transitions.filter(t=>t.metadata.digitalAttribution).map(t=>t.id));
  const index=new Map(record.entries.map(e=>[e.id,e]));
  for(const target of record.entries){
    if(target.type!=='QuestionInstance')continue;
    const req=plan.visits[target.id],lead=req.lead;
    if(!edges.has(lead?.edge))continue;
    const prior=index.get(lead.from),source=index.get(prior.targetInstanceId);
    const scope=source.metadata.context?.digitalOperation;
    if(!scope||Object.keys(scope).length!==3||!text(scope.operationId)||!text(scope.systemId)||
        !within(instant(scope.observedAt),source.timeContext)||
        !equal(source.timeContext,target.timeContext)||
        source.metadata.eventId!==target.metadata.eventId||
        scope.operationId!==target.subjectBindings.operationId||
        scope.systemId!==target.subjectBindings.systemId||
        (source.subjectBindings.operationId&&scope.operationId!==source.subjectBindings.operationId))
      return fail('Operator requires the same event, operation, system and interval');
    const proof=matchingAssessment(graph,source,plan);
    if(proof){
      const match=index.get(index.get(proof).targetInstanceId);
      if(!equal(match.metadata.context?.digitalOperation,scope))
        return fail('Operation differs from the matching record');
    }
    // A navigation link must cite the observation supporting the source answer.
    // An unrelated contextual note cannot license attributing a different event.
    const basis=index.get(lead.basis);
    if(!prior.inputs.some(i=>i.entryId===basis.id&&i.role==='supports')||
        !basis.evidenceRefIds.some(id=>{
          const ref=index.get(id).metadata;
          return ref.recordId===source.metadata.recordId&&ref.sourceFamily===source.metadata.sourceFamily;
        }))return fail('Attribution link lacks direct support from the selected record');
    if(!req.findings.some(f=>f.entryId===prior.id&&f.role==='context'))
      return fail('Operator assessment must cite the source operation as context');
  }
  return base;
}
