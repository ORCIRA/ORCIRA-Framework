// The receiver pins the visit, reviewed result and direct exhibits. These
// checks recompute the answer from the cited rows, including coverage claims.
import {isDeepStrictEqual as equal} from 'node:util';
import {instant,within} from '../v8/evidence.mjs';

const scopes=new Map([
  ['quantity','subject ledgerId populationId unitId cutoffId totalId'],
  ['overlap','subject leftSetId rightSetId identityRule'],
  ['all-members','subject populationId criterionId']
]);
const id=x=>typeof x==='string'&&x.length>0&&x.trim()===x;
const uri=x=>id(x)&&/^[a-z][a-z0-9+.-]*:.+$/i.test(x)&&
  !/[\s\x00-\x1f\x7f<>"{}|\\^`]|%(?![a-f\d]{2})/i.test(x)&&URL.canParse(x);
const count=x=>Number.isSafeInteger(x)&&x>=0;
function exact(row,fields){
  return row!==null&&typeof row==='object'&&!Array.isArray(row)&&
    Object.keys(row).length===fields.length&&fields.every(k=>Object.hasOwn(row,k));
}
function bounded(window){
  const fields=['status','start','end'];
  if(window?.precision!==undefined){
    if(!id(window.precision))return false;
    fields.push('precision');
  }
  return exact(window,fields)&&within(instant(window.start),window);
}
const cutoff=b=>instant(b.cutoffId.slice('urn:orcira:asof:'.length));
const target=b=>Number(b.totalId.slice('urn:orcira:count:'.length));

function quantity({yes,b,window,f,proof,covered}){
  if(!exact(f,['coverage','receipts','corrections'])||
     !Array.isArray(f.receipts)||!Array.isArray(f.corrections)||
     !covered(f.coverage,b,{receiptCount:f.receipts.length,correctionCount:f.corrections.length})||
     !f.coverage.complete)return false;

  const ids=new Set(),last=new Map(),asOf=new Map(),until=cutoff(b);
  function apply(row,correction){
    const fields='receiptId observedAt units inPopulation'+(correction?' correctionId':'');
    if(!proof(row,b,fields)||!uri(row.receiptId)||!count(row.units)||
       typeof row.inPopulation!=='boolean')return false;
    const time=instant(row.observedAt),id=correction?row.correctionId:row.receiptId;
    if(!within(time,window)||!uri(id)||ids.has(id))return false;
    // Each correction is a full replacement. Ties for a receipt cannot
    // establish a unique latest version, even with different zone offsets.
    if(correction&&(!last.has(row.receiptId)||time<=last.get(row.receiptId)))return false;
    ids.add(id);
    last.set(row.receiptId,time);
    if(time<=until)asOf.set(row.receiptId,row);
    return true;
  }
  for(const row of f.receipts)if(!apply(row,false))return false;
  const ordered=f.corrections.toSorted((a,z)=>instant(a?.observedAt)-instant(z?.observedAt));
  for(const row of ordered)if(!apply(row,true))return false;
  let total=0;
  for(const row of asOf.values())if(row.inPopulation)total+=row.units;
  return count(total)&&yes===(total===target(b));
}

function overlap({yes,b,f,proof,covered}){
  if(!exact(f,['left','right']))return false;
  function keys(side,setId){
    const scope={subject:b.subject,setId,identityRule:b.identityRule};
    if(!exact(side,['coverage','members'])||!Array.isArray(side.members)||
       !covered(side.coverage,scope,{memberCount:side.members.length}))return null;
    const found=new Set();
    for(const row of side.members){
      if(!proof(row,scope,'memberKey')||!uri(row.memberKey)||found.has(row.memberKey))return null;
      found.add(row.memberKey);
    }
    return found;
  }
  const left=keys(f.left,b.leftSetId),right=keys(f.right,b.rightSetId);
  if(!left||!right)return false;
  for(const key of left)if(right.has(key))return yes;
  return !yes&&f.left.coverage.complete&&f.right.coverage.complete;
}

function allMembers({yes,b,f,proof,covered}){
  if(!exact(f,['coverage','members'])||!Array.isArray(f.members)||
     !covered(f.coverage,b,{memberCount:f.members.length}))return false;
  const seen=new Set();
  let qualifying=0,counterexample=false,unresolved=false;
  for(const row of f.members){
    if(!proof(row,b,'memberId qualifies met')||!uri(row.memberId)||seen.has(row.memberId)||
       ![true,false,null].includes(row.qualifies)||![true,false,null].includes(row.met))return false;
    seen.add(row.memberId);
    if(row.qualifies===null)unresolved=true;
    if(row.qualifies===true){
      qualifying++;
      if(row.met===false)counterexample=true;
      if(row.met===null)unresolved=true;
    }
  }
  return yes?f.coverage.complete&&qualifying>0&&!unresolved&&!counterexample:counterexample;
}

export function checkAggregate(key,answer,b,window,facts,refs){
  if(!scopes.has(key)||!['yes','no','unknown'].includes(answer)||
     !exact(b,scopes.get(key).split(' '))||!Object.values(b).every(uri)||
     !bounded(window)||!Array.isArray(refs)||!refs.length)return false;
  if(key==='quantity'&&(!/^urn:orcira:count:(0|[1-9]\d*)$/.test(b.totalId)||!count(target(b))||
     !b.cutoffId.startsWith('urn:orcira:asof:')||!within(cutoff(b),window)))return false;
  if(key==='overlap'&&b.leftSetId===b.rightSetId)return false;
  const direct=new Set(),used=new Set();
  for(const ref of refs){
    const exhibit=ref?.metadata?.exhibitId;
    if(!id(exhibit)||direct.has(exhibit)||(ref.type!==undefined&&ref.type!=='EvidenceReference'))return false;
    direct.add(exhibit);
  }
  // For Unknown the receiver separately checks all citations on the pause.
  if(answer==='unknown')return exact(facts,['status'])&&facts.status==='unresolved';

  function proof(row,scope,fields){
    if(!exact(row,[...Object.keys(scope),...fields.split(' '),'exhibitIds'])||
       !Object.keys(scope).every(k=>row[k]===scope[k]))return false;
    const ids=row.exhibitIds;
    if(!Array.isArray(ids)||!ids.length||new Set(ids).size!==ids.length)return false;
    for(const exhibit of ids){
      if(!direct.has(exhibit))return false;
      used.add(exhibit);
    }
    return true;
  }
  function covered(row,scope,counts){
    return proof(row,scope,'window complete '+Object.keys(counts).join(' '))&&
      equal(row.window,window)&&typeof row.complete==='boolean'&&
      Object.keys(counts).every(k=>row[k]===counts[k]);
  }
  const check=key==='quantity'?quantity:key==='overlap'?overlap:allMembers;
  return check({yes:answer==='yes',b,window,f:facts,proof,covered})&&used.size===direct.size;
}

// Synthetic receiver examples. Each exhibit may attest more than one fact.
export function exampleAggregate(key,answer,b,window,refs){
  if(answer==='unknown')return {status:'unresolved'};
  const yes=answer==='yes',exhibitIds=refs.map(r=>r.metadata.exhibitId);
  const common={...b,exhibitIds};
  const coverage={...common,window,complete:true};
  switch(key){
    case 'quantity':{
      const units=yes?target(b):target(b)===0?1:0;
      return {coverage:{...coverage,receiptCount:1,correctionCount:0},
        receipts:[{...common,receiptId:'urn:receipt:1',observedAt:window.start,units,inPopulation:true}],
        corrections:[]};
    }
    case 'overlap':{
      function side(setId,memberKey){
        const scope={subject:b.subject,setId,identityRule:b.identityRule,exhibitIds};
        return {coverage:{...scope,window,complete:!yes,memberCount:1},members:[{...scope,memberKey}]};
      }
      return {left:side(b.leftSetId,'urn:member:1'),right:side(b.rightSetId,yes?'urn:member:1':'urn:member:2')};
    }
    case 'all-members':
      return {coverage:{...coverage,complete:yes,memberCount:1},
        members:[{...common,memberId:'urn:member:1',qualifies:true,met:yes}]};
    default:throw new Error('Unexpected aggregate '+key);
  }
}
