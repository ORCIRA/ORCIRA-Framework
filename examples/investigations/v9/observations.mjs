// The receiver pins the result, scope and direct exhibits to a reviewed visit.
// These checks test the consistency of those attestations, not their authenticity.
import {differentMaterial,instant,within} from '../v8/evidence.mjs';

const id=x=>typeof x==='string'&&x.length>0&&x.trim()===x;
function exact(row,fields){
  return row!==null&&typeof row==='object'&&!Array.isArray(row)&&
    Object.keys(row).length===fields.length&&fields.every(k=>Object.hasOwn(row,k));
}
function independent(refs){
  const usable=refs.filter(r=>['recordId','sourceFamily','materialId'].every(k=>id(r.metadata[k])));
  return usable.some(a=>usable.some(b=>differentMaterial(a,b)&&
    a.metadata.recordId!==b.metadata.recordId&&a.metadata.sourceFamily!==b.metadata.sourceFamily));
}

function order({yes,b,f,at,proof}){
  const bound=(row,event)=>proof(row,'eventId min max',[])&&row.eventId===event&&
    at(row.min)&&at(row.max)&&instant(row.min)<=instant(row.max);
  if(!exact(f,['left','right'])||!bound(f.left,b.leftId)||!bound(f.right,b.rightId))return false;
  // Equality disproves strict precedence. Overlap allowing either outcome cannot decide it.
  return yes?instant(f.left.max)<instant(f.right.min):instant(f.right.max)<=instant(f.left.min);
}

const actionFields='personId objectId revisionId activityId unitKind'.split(' ');
function threshold({yes,b,f,at,proof}){
  if(!exact(f,['coverage','items'])||!proof(f.coverage,'complete')||
     typeof f.coverage.complete!=='boolean'||!Array.isArray(f.items))return false;
  const distinct=new Set();
  for(const item of f.items){
    if(!proof(item,'kind itemId observedAt',actionFields)||item.kind!=='personal-action'||
       !id(item.itemId)||!at(item.observedAt))return false;
    distinct.add(item.itemId);
  }
  const target=Number(b.thresholdId.split(':').at(-1));
  return yes?distinct.size>=target:f.coverage.complete&&distinct.size<target;
}

function actor({yes,f,at,proof,refs}){
  if(yes)return proof(f,'status observedAt delegationResolved unattendedExcluded')&&
    f.status==='identified'&&at(f.observedAt)&&f.delegationResolved===true&&
    f.unattendedExcluded===true&&independent(refs);
  return proof(f,'status observedAt exclusionId authoritative')&&f.status==='excluded'&&
    at(f.observedAt)&&id(f.exclusionId)&&f.authoritative===true;
}

const excluded=(f,proof)=>proof(f,'status complete')&&f.status==='excluded'&&f.complete===true;
function display({yes,f,at,proof}){
  return yes?proof(f,'status observedAt')&&f.status==='visible'&&at(f.observedAt):excluded(f,proof);
}

function partTrace({yes,f,at,proof}){
  if(!yes&&excluded(f,proof))return true;
  const dates='status deliveredAt createdAt';
  if(!proof(f,yes?dates+' kind traceId':dates)||!at(f.deliveredAt)||!at(f.createdAt))return false;
  if(!yes)return f.status==='predates'&&instant(f.createdAt)<instant(f.deliveredAt);
  return f.status==='traced'&&['transfer','extraction'].includes(f.kind)&&id(f.traceId)&&
    instant(f.deliveredAt)<=instant(f.createdAt);
}

function artifactRisk({yes,f,at,proof,refs}){
  const fields='status method alternative complete';
  if(f?.method==='observed-behavior'){
    if(!proof(f,fields+' observedAt observationId')||!at(f.observedAt)||!id(f.observationId))return false;
  }else if(!proof(f,fields+' analysisId reproduced')||f.method!=='reproduced-analysis'||
            !id(f.analysisId)||f.reproduced!==true||!independent(refs))return false;
  if(yes)return f.status==='met'&&f.alternative==='excluded'&&typeof f.complete==='boolean';
  return f.status==='refuted'&&f.complete===true&&['supported','excluded'].includes(f.alternative);
}

function payload({yes,f,proof}){
  return proof(f,'side payloadBytes final')&&f.side==='receiver'&&
    typeof f.final==='boolean'&&Number.isSafeInteger(f.payloadBytes)&&
    (yes?f.payloadBytes>0:f.final&&f.payloadBytes===0);
}

const checks=new Map([
  ['payload',['transferId',payload]],
  ['order',['leftId rightId',order]],
  ['threshold',[[...actionFields,'thresholdId'].join(' '),threshold]],
  ['actor-test',['personId operationId systemId roleId',actor]],
  ['display',['revisionId itemId systemId viewId',display]],
  ['part-trace',['messageId mailboxId revisionId partId attachmentId fileVersion systemId',partTrace]],
  ['artifact-risk',['artifactVersion criterionId alternativeId analysisScope',artifactRisk]]
]);

export function checkObservation(key,answer,bindings,window,facts,refs){
  if(!checks.has(key)||!['yes','no','unknown'].includes(answer))return false;
  const [names,check]=checks.get(key),scope=names.split(' ');
  if(!exact(bindings,['subject',...scope])||!Object.values(bindings).every(id)||
     !within(instant(window?.start),window)||!Array.isArray(refs)||!refs.length)return false;
  if(key==='order'&&bindings.leftId===bindings.rightId)return false;
  if(key==='threshold'&&(!/^urn:orcira:count:[1-9]\d*$/.test(bindings.thresholdId)||
     !Number.isSafeInteger(Number(bindings.thresholdId.split(':').at(-1)))))return false;
  const direct=new Set();
  for(const ref of refs){
    const exhibit=ref?.metadata?.exhibitId;
    if(!id(exhibit)||direct.has(exhibit))return false;
    direct.add(exhibit);
  }
  if(answer==='unknown')return exact(facts,['status'])&&facts.status==='unresolved';

  const cited=new Set();
  function proof(row,fields,bindingsToCheck=scope){
    if(!exact(row,[...bindingsToCheck,...fields.split(' '),'exhibitIds'])||
       !bindingsToCheck.every(k=>row[k]===bindings[k]))return false;
    const ids=row.exhibitIds;
    if(!Array.isArray(ids)||!ids.length||new Set(ids).size!==ids.length)return false;
    for(const value of ids){
      if(!direct.has(value))return false;
      cited.add(value);
    }
    return true;
  }
  const at=value=>within(instant(value),window);
  return check({yes:answer==='yes',b:bindings,f:facts,refs,at,proof})&&cited.size===direct.size;
}
