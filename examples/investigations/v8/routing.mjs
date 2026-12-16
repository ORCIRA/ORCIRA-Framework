import {checkBoundLeads} from '../v7/routing.mjs';
import {isDeepStrictEqual as equal} from 'node:util';

export function checkRoutes(graph,record,plan){
  const review=reason=>({status:'review',reasons:[reason]});
  if(graph.version!=='4.0.0-draft.8')return review('Wrong Core version');
  return checkPhysicalLeads(graph,record,plan);
}

// Versioned entry points check their own graph before sharing these rules.
export function checkPhysicalLeads(graph,record,plan){
  const review=reason=>({status:'review',reasons:[reason]});
  const base=checkBoundLeads(graph,record,plan);
  if(base.status!=='pass')return base;
  const index=new Map(record.entries.map(e=>[e.id,e]));
  for(const v of record.entries){
    if(v.type!=='QuestionInstance'||v.origin.kind!=='transition')continue;
    const lead=plan.visits[v.id].lead;
    if(!lead.edge.endsWith(':asset-use-yes-operator'))continue;
    const prior=index.get(index.get(lead.from).targetInstanceId);
    if(!equal(prior.timeContext,v.timeContext))return review('Operator window differs from observed use');
  }
  return base;
}
