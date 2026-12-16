// Apply after bundle and composition validation. These are explicit, scoped
// attestations. The receiver does not infer facts from descriptions of exhibits.
import {isDeepStrictEqual as equal} from 'node:util';
import {checkDeclaredResults} from '../v7/evidence.mjs';
import {checkRoutes} from './routing.mjs';

const text=x=>typeof x==='string'&&!!x.trim();
const review=reason=>({status:'review',reasons:[reason]});
const role={yes:'supports',no:'contradicts',unknown:'context'};
const only=(obj,keys)=>Object.keys(obj).every(k=>keys.includes(k));
function cited(ids,refs,all=false){
  return Array.isArray(ids)&&ids.length>0&&ids.every(text)&&new Set(ids).size===ids.length&&
    (!all||ids.length===refs.length)&&ids.every(id=>refs.some(e=>e.metadata.exhibitId===id));
}

export function instant(value){
  if(!text(value)||!/^\d{4}-\d\d-\d\dT(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?:\.\d{1,3})?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)$/.test(value))
    return NaN;
  const date=new Date(value.slice(0,10)+'T00:00:00Z');
  if(!Number.isFinite(+date)||!date.toISOString().startsWith(value.slice(0,10)))return NaN;
  return Date.parse(value);
}
export function within(timestamp,window){
  return window?.status==='bounded' && instant(window.start)<=timestamp && timestamp<=instant(window.end);
}

// A direct observation of a serial needs no alias history. For a tag, require
// a single physical interpretation at the operation time, including overlaps.
function assetUse(r,answer,refs,fields){
  if(r.status==='unresolved')return answer==='unknown'&&only(r,fields);
  if(!text(r.serialId))return false;
  if(r.status==='excluded')return answer==='no'&&r.authoritative===true&&r.complete===true&&
    only(r,[...fields,'serialId','authoritative','complete']);
  const time=instant(r.observedAt);
  if(!within(time,r.window)||!text(r.observedId))return false;
  const allowed=[...fields,'serialId','observedId','observedAt'];
  if('tagId' in r){
    allowed.push('tagId','tagHistory');
    if(!text(r.tagId)||!Array.isArray(r.tagHistory))return false;
    const matches=new Set();
    for(const h of r.tagHistory){
      if(!text(h?.serialId)||h.tagId!==r.tagId||!cited(h.exhibitIds,refs)||
         !within(instant(h.window?.start),h.window))return false;
      if(within(time,h.window))matches.add(h.serialId);
    }
    if(matches.size!==1||!matches.has(r.observedId))return false;
  }
  if(r.status==='observed')return answer==='yes'&&r.observedId===r.serialId&&only(r,allowed);
  return r.status==='other-item'&&answer==='no'&&r.uniqueOperation===true&&
    r.observedId!==r.serialId&&only(r,[...allowed,'uniqueOperation']);
}

export function differentMaterial(a,b){
  return a.metadata.exhibitId!==b.metadata.exhibitId&&a.metadata.materialId!==b.metadata.materialId&&
    (!a.locator||a.locator!==b.locator)&&
    (!a.integrity?.digest||a.integrity.digest!==b.integrity?.digest);
}
function independent(a,b){
  return differentMaterial(a,b)&&text(a.metadata.recordId)&&text(b.metadata.recordId)&&
    a.metadata.recordId!==b.metadata.recordId&&a.metadata.sourceFamily!==b.metadata.sourceFamily;
}
function operator(r,answer,refs,fields){
  if(r.status==='unresolved')return answer==='unknown'&&only(r,fields);
  if(!within(instant(r.observedAt),r.window))return false;
  if(r.status==='unattended')return answer==='no'&&text(r.executionId)&&
    only(r,[...fields,'observedAt','executionId']);
  return r.status==='identified'&&answer==='yes'&&text(r.personId)&&r.delegationResolved===true&&
    r.unattendedExcluded===true&&only(r,[...fields,'observedAt','personId','delegationResolved','unattendedExcluded'])&&
    refs.some(a=>refs.some(b=>independent(a,b)));
}

export function checkEvidence(graph,record,plan){
  const route=checkRoutes(graph,record,plan);
  if(route.status!=='pass')return route;
  return checkTypedEvidence(record,plan);
}

// As in draft.7, a pinned caller must validate routing first.
export function checkTypedEvidence(record,plan){
  const declared=checkDeclaredResults(record,plan);
  if(declared.status!=='pass')return declared;
  const entries=new Map(record.entries.map(e=>[e.id,e]));
  const retired=new Set(record.entries.map(e=>e.supersedes?.entryId).filter(Boolean));
  const paused=new Map();
  const direct=a=>a.inputs.filter(i=>i.role===role[a.outcome])
    .flatMap(i=>entries.get(i.entryId).evidenceRefIds??[]).map(id=>entries.get(id));
  for(const a of record.entries){
    if(a.type!=='Assessment'||retired.has(a.id))continue;
    const v=entries.get(a.targetInstanceId),req=plan.visits[v.id],fail=why=>review(v.id+' '+why);
    const refs=direct(a),p=a.metadata?.pause;
    // A new source can resolve the same scoped event. Preserve that prior
    // uncertainty as context. A different event or window is a separate lead.
    const scope=JSON.stringify([v.questionId,req.eventId,Object.entries(v.subjectBindings).sort(),
      Date.parse(v.timeContext.start),Date.parse(v.timeContext.end)]);
    const previous=paused.get(scope);
    if(previous&&(previous.targetInstanceId===v.id||
        !a.inputs.some(i=>i.entryId===previous.id&&i.role==='context')))
      return fail('Reopening requires a new visit citing the paused assessment as context');
    paused.delete(scope);
    if(a.outcome==='unknown'){
      paused.set(scope,a);
      if(!text(p?.gap)||!text(p.reopen)||p.gap.trim()===p.reopen.trim()||
         !only(p,['gap','reopen','exhibitIds'])||!equal(p,req.pause)||!cited(p.exhibitIds,refs,true))
        return fail('Unknown requires a matching gap, reopening condition and direct exhibits');
    }else if(p!==undefined||req.pause!==undefined)return fail('Pause belongs to an Unknown assessment');
    const k=v.questionId.split(':').at(-1),r=a.metadata?.result;
    if(k==='asset-use'||k==='operator'){
      // An unresolved operator may be documented entirely by the cited pause.
      if(k==='operator'&&a.outcome==='unknown'&&r===undefined)continue;
      const bindings=k==='operator'?['subject','operationId','systemId','operatorBasis']:
        ['subject','operationId','systemId','assetId'];
      const fields=[...bindings,'window','status','basis','exhibitIds'];
      if(!r||!text(r.basis)||!equal(r.window,v.timeContext)||!cited(r.exhibitIds,refs,true)||
          !only(v.subjectBindings,bindings)||bindings.some(key=>r[key]!==v.subjectBindings[key]))
        return fail('Missing or unbound '+k+' result');
      if(!(k==='asset-use'?assetUse:operator)(r,a.outcome,refs,fields))return fail('Unsupported '+k+' answer');
    }
    const lead=req.lead;
    if(!lead)continue;
    const parent=entries.get(lead.from),prev=entries.get(parent.targetInstanceId).questionId.split(':').at(-1);
    if(k!=='asset-use'&&prev!=='asset-use')continue;
    const prior=parent.metadata?.result;
    if(k==='custody'||prev==='custody'){
      const transfer=k==='custody'?r:prior,use=k==='asset-use'?r:prior;
      if(transfer.hardware&&use.serialId&&transfer.hardware.serialId!==use.serialId)
        return fail('Physical identifier changed between transfer and use');
    }
    if(k==='operator'&&a.outcome!=='unknown'&&instant(r.observedAt)!==instant(prior.observedAt))
      return fail('Operator evidence concerns a different operation time');
    // Repeating an assignment, handoff or usage observation cannot supply the
    // new fact. Context can be reused to explain why a lead remains open.
    if(a.outcome!=='unknown'&&!refs.some(e=>direct(parent).every(x=>differentMaterial(x,e))))
      return fail('Follow-up lacks distinct direct material');
  }
  return declared;
}
