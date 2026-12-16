// Apply after historical bundle and composition checks. The graph must be pinned by the receiver.
import {checkVisitPlan} from '../v6/routing.mjs';
import {isDeepStrictEqual as equal} from 'node:util';

export function checkRoutes(graph,record,plan){
  const fail=reason=>({status:'review', reasons:[reason]});
  if(graph.version!=='4.0.0-draft.7')return fail('Wrong Core version');
  return checkBoundLeads(graph,record,plan);
}

// Versioned callers must verify their own graph before sharing the lead checks.
export function checkBoundLeads(graph,record,plan){
  const fail=reason=>({status:'review',reasons:[reason]});
  const prior=checkVisitPlan(graph,record,plan);
  if(prior.status==='review')return prior;
  const entries=new Map(record.entries.map(e=>[e.id,e]));
  const edges=new Map(graph.transitions.map(t=>[t.id,t]));
  const selected=new Map(record.entries.filter(v=>v.type==='Decision'&&v.targetInstanceId)
    .map(v=>[v.targetInstanceId,entries.get(v.selectedAssessmentId)]));
  // An ordered ledger can support several stages. Require a new scoped row or
  // observation, rather than counting the same observation twice.
  function materials(a){
    const role={yes:'supports',no:'contradicts',unknown:'context'}[a.outcome];
    return new Set(a.inputs.filter(i=>i.role===role)
      .flatMap(i=>entries.get(i.entryId)?.evidenceRefIds??[])
      .map(id=>entries.get(id)).map(ref=>ref.integrity?.digest||ref.locator||ref.metadata.materialId));
  }
  for(const target of record.entries){
    if(target.type!=='QuestionInstance'||target.origin.kind!=='transition')continue;
    const lead=plan.visits[target.id].lead;
    const edge=edges.get(lead.edge);
    if(!edge?.metadata.introduced)continue;
    const source=entries.get(entries.get(lead.from).targetInstanceId);
    const left=source.subjectBindings,right=target.subjectBindings;
    for(const k of edge.metadata.retainBindings){
      if(left[k]!==right[k])return fail('Changed retained binding '+k);
    }
    if(left.memberId||right.memberId){
      const member=left.memberId||right.memberId;
      const list=(left.memberId?target:source).metadata.members;
      if(!list?.includes(member)||!equal(source.timeContext,target.timeContext))
        return fail('Member outside the manifest or collection window');
    }
    if(source.questionId===target.questionId){
      const key=right.stageId?'stageId':'transferId';
      const priorItems=materials(entries.get(lead.from)),next=selected.get(target.id);
      if(!next||![...materials(next)].some(id=>!priorItems.has(id)))return fail('New stage or transfer requires fresh material');
      if(left[key]===right[key])return fail('Repeated '+key+' on a follow-up for a different event');
    }
  }
  return prior;
}
