import {checkPremises} from './premise.mjs';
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
  if(graph.version!=='4.0.0-draft.10')return fail('Wrong Core version');
  const base=checkPhysicalLeads(graph,record,plan);
  if(base.status!=='pass')return base;
  // The inherited checker enforces a documented link. A link cannot silently
  // rename one of the fixed identifiers even when its declared target is edited.
  const routes=new Map(graph.transitions.map(e=>[e.id,e]));
  const edges=new Set(graph.transitions.filter(t=>t.metadata.digitalAttribution).map(t=>t.id));
  const index=new Map(record.entries.map(e=>[e.id,e]));
  for(const target of record.entries){
    if(target.type!=='QuestionInstance')continue;
    const req=plan.visits[target.id],lead=req.lead;
    if(!lead)continue;
    const edge=routes.get(lead.edge);
    const from=index.get(index.get(lead.from).targetInstanceId);
    const same=(left,right)=>text(from.subjectBindings[left])&&
      from.subjectBindings[left]===target.subjectBindings[right];
    if(edge.metadata.retainBindings?.some(key=>!same(key,key))||
       Object.entries(edge.metadata.bindingMap??{}).some(([left,right])=>!same(left,right)))
      return fail('The linked question changed a required identifier');
    if(edge.metadata.resourcePath&&!same('resourceId','resourceId')){
      const obs=index.get(lead.basis),path=lead.resourcePath;
      if(!text(path?.relation)||!['contains','governs'].includes(path.relation)||
         !text(path.exhibitId)||path.parentId!==from.subjectBindings.resourceId||
         path.childId!==target.subjectBindings.resourceId||
         !obs.evidenceRefIds.some(id=>index.get(id).metadata.exhibitId===path.exhibitId)||
         !obs.metadata.links.some(link=>link.target===target.id&&link.transition===edge.id&&
            equal(link.resourcePath,path)&&equal(link.subjects,target.subjectBindings)&&
            equal(link.interval,target.timeContext)&&link.eventId===target.metadata.eventId))
        return fail('A different resource needs a directly evidenced parent and child');
    }
    if(!edges.has(lead.edge))continue;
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
  return checkPremises(graph,record,plan);
}
