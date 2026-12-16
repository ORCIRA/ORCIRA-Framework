// Validate the cited attestations within a pinned visit. The receiver checks
// the visit, direct evidence, and any pause against the reviewed plan.
import {isDeepStrictEqual as equal} from 'node:util';
import {instant,within} from '../v8/evidence.mjs';

const id=x=>typeof x==='string'&&x.length>0&&x.trim()===x;
const uri=x=>id(x)&&/^[a-z][a-z0-9+.-]*:.+$/i.test(x)&&
  !/[\s\x00-\x1f\x7f<>"{}|\\^`]|%(?![a-f\d]{2})/i.test(x)&&URL.canParse(x);
const count=x=>Number.isSafeInteger(x)&&x>=0;
const numeric=x=>Number.isFinite(x)&&Math.abs(x)<=Number.MAX_SAFE_INTEGER;
const target=b=>Number(b.countClaim.slice('urn:orcira:count:'.length));
function exact(row,fields){
  return row!==null&&typeof row==='object'&&!Array.isArray(row)&&
    Object.keys(row).length===fields.length&&fields.every(k=>Object.hasOwn(row,k));
}
function bounded(w){
  const fields=['status','start','end'];
  if(w?.precision!==undefined){
    if(!id(w.precision))return false;
    fields.push('precision');
  }
  return exact(w,fields)&&within(instant(w.start),w);
}

function entityCount({yes,b,f,proof,at}){
  if(!exact(f,['coverage','rows'])||!Array.isArray(f.rows)||
     !proof(f.coverage,b,'complete rowCount')||typeof f.coverage.complete!=='boolean'||
     f.coverage.rowCount!==f.rows.length)return false;
  const rows=new Map(),keys=new Set();
  let resolved=f.coverage.complete;
  for(const row of f.rows){
    if(!proof(row,b,'rowId observedAt stable entityKey')||!uri(row.rowId)||!at(row.observedAt)||
       typeof row.stable!=='boolean'||(row.stable?!uri(row.entityKey):row.entityKey!==null))return false;
    const prior=rows.get(row.rowId);
    if(prior&&(prior.entityKey!==row.entityKey||instant(prior.observedAt)!==instant(row.observedAt)))return false;
    rows.set(row.rowId,row);
    if(row.stable)keys.add(row.entityKey);
    else resolved=false;
  }
  // Further identities cannot undo a verified lower bound above the claim.
  return yes?resolved&&keys.size===target(b):keys.size>target(b)||(resolved&&keys.size<target(b));
}

function exceeds({yes,b,f,proof}){
  const {subject,unitId,populationId}=b;
  const bound=(row,metricId)=>proof(row,{subject,metricId,unitId,populationId},'scale denominator lower upper')&&
    numeric(row.scale)&&row.scale>0&&numeric(row.denominator)&&row.denominator>0&&
    numeric(row.lower)&&numeric(row.upper)&&row.lower<=row.upper;
  if(!exact(f,['left','right'])||!bound(f.left,b.leftMetricId)||!bound(f.right,b.rightMetricId)||
     f.left.scale!==f.right.scale||f.left.denominator!==f.right.denominator)return false;
  return yes?f.left.lower>f.right.upper:f.left.upper<=f.right.lower;
}

function fieldPresent({yes,b,f,proof,at}){
  if(!exact(f,['coverage','fields'])||!Array.isArray(f.fields)||
     !proof(f.coverage,b,'source verified complete fieldCount')||
     f.coverage.source!=='stored'||f.coverage.verified!==true||typeof f.coverage.complete!=='boolean'||
     f.coverage.fieldCount!==f.fields.length)return false;
  const seen=new Set();
  let found=false;
  for(const row of f.fields){
    if(!proof(row,b,'rowId observedAt value')||!uri(row.rowId)||seen.has(row.rowId)||!at(row.observedAt))return false;
    seen.add(row.rowId);
    // Null and blank text are empty. Zero and false are populated scalars.
    const v=row.value;
    if(v===null||(typeof v==='string'&&!v.trim()))continue;
    if(typeof v!=='string'&&typeof v!=='boolean'&&!numeric(v))return false;
    found=true;
  }
  return yes?found:f.coverage.complete&&!found;
}

function partition({yes,b,f,proof}){
  if(!exact(f,['coverage','allocations'])||!Array.isArray(f.allocations)||
     !proof(f.coverage,b,'exclusive exhaustive singleCredit complete groupCount populationCount activityCount'))return false;
  const c=f.coverage;
  if(c.exclusive!==true||c.exhaustive!==true||c.singleCredit!==true||typeof c.complete!=='boolean'||
     c.groupCount!==f.allocations.length||!count(c.populationCount)||!count(c.activityCount))return false;
  // A group ledger need not name individuals. Its scope must explicitly
  // certify disjoint membership and one credit per qualifying contribution.
  const {subject,populationId,activityId}=b,seen=new Set();
  let members=0,activities=0,selected;
  for(const row of f.allocations){
    if(!proof(row,{subject,populationId,activityId},'groupId memberCount contributions')||
       !uri(row.groupId)||seen.has(row.groupId)||!count(row.memberCount)||!count(row.contributions)||
       (row.memberCount===0&&row.contributions>0))return false;
    seen.add(row.groupId);
    members+=row.memberCount;
    activities+=row.contributions;
    if(row.groupId===b.groupId)selected=row.contributions;
  }
  return members===c.populationCount&&activities===c.activityCount&&
    (yes?selected>0:c.complete&&selected===0);
}

const checks=new Map([
  ['entity-count',['populationId entityKind identityRule countClaim',entityCount]],
  ['exceeds',['leftMetricId rightMetricId unitId populationId',exceeds]],
  ['field-present',['artifactId revisionId fieldId',fieldPresent]],
  ['partition',['populationId groupId activityId',partition]]
]);

export function checkMeasure(key,answer,b,window,facts,refs){
  if(!checks.has(key)||!['yes','no','unknown'].includes(answer))return false;
  const [names,check]=checks.get(key);
  if(!exact(b,['subject',...names.split(' ')])||!Object.values(b).every(uri)||
     !bounded(window)||!Array.isArray(refs)||!refs.length)return false;
  if(key==='entity-count'&&(!/^urn:orcira:count:(0|[1-9]\d*)$/.test(b.countClaim)||!count(target(b))))return false;
  if(key==='exceeds'&&b.leftMetricId===b.rightMetricId)return false;
  const direct=new Set(),used=new Set();
  for(const ref of refs){
    const exhibit=ref?.metadata?.exhibitId;
    if(!id(exhibit)||direct.has(exhibit)||(ref.type!==undefined&&ref.type!=='EvidenceReference'))return false;
    direct.add(exhibit);
  }
  if(answer==='unknown')return exact(facts,['status'])&&facts.status==='unresolved';
  function proof(row,scope,fields){
    if(!exact(row,[...Object.keys(scope),...fields.split(' '),'window','exhibitIds'])||
       !Object.keys(scope).every(k=>row[k]===scope[k])||!equal(row.window,window))return false;
    const ids=row.exhibitIds;
    if(!Array.isArray(ids)||!ids.length||new Set(ids).size!==ids.length)return false;
    for(const exhibit of ids){
      if(!direct.has(exhibit))return false;
      used.add(exhibit);
    }
    return true;
  }
  const at=value=>within(instant(value),window);
  return check({yes:answer==='yes',b,f:facts,proof,at})&&used.size===direct.size;
}

// Small synthetic examples for the receiver tests. A single exhibit may cover
// several rows, including separate metrics of the same population.
export function exampleMeasure(key,answer,b,window,refs){
  if(answer==='unknown')return {status:'unresolved'};
  const yes=answer==='yes',exhibitIds=refs.map(r=>r.metadata.exhibitId);
  const common={...b,window,exhibitIds},coverage={...common,complete:true};
  switch(key){
    case 'entity-count':{
      const n=yes?target(b):target(b)===0?1:0;
      if(!count(n)||n>10000)throw new RangeError('Expected a small synthetic entity count');
      const rows=Array.from({length:n},(_,i)=>({...common,rowId:'urn:row:'+i,observedAt:window.start,
        stable:true,entityKey:'urn:entity:'+i}));
      return {coverage:{...coverage,rowCount:rows.length},rows};
    }
    case 'exceeds':{
      const {subject,unitId,populationId}=b;
      const metric=(metricId,lower,upper)=>({subject,metricId,unitId,populationId,window,exhibitIds,
        scale:1,denominator:1,lower,upper});
      return {left:metric(b.leftMetricId,yes?5:1,yes?6:3),right:metric(b.rightMetricId,3,4)};
    }
    case 'field-present':{
      const fields=yes?[{...common,rowId:'urn:row:1',observedAt:window.start,value:'confirmed'}]:[];
      return {coverage:{...coverage,source:'stored',verified:true,complete:!yes,fieldCount:fields.length},fields};
    }
    case 'partition':{
      const other=b.groupId==='urn:group:other'?'urn:group:second':'urn:group:other';
      return {coverage:{...coverage,exclusive:true,exhaustive:true,singleCredit:true,complete:!yes,
        groupCount:2,populationCount:3,activityCount:1},
        allocations:[{...common,memberCount:2,contributions:yes?1:0},
          {...common,groupId:other,memberCount:1,contributions:yes?0:1}]};
    }
    default:throw new Error('Unexpected measure '+key);
  }
}
