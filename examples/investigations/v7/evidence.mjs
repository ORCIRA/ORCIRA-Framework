// Optional strict profile for a full draft.7 exchange. The historical validator
// and composition check still run first. A compact trial response is not an exchange.
import {isDeepStrictEqual as equal} from 'node:util';
import {checkConclusions} from './conclusions.mjs';
import {checkResult} from './results.mjs';
import {checkRoutes} from './routing.mjs';

const names=new Set(['lineage','distinct','member','inventory','custody']);
const review=reason=>({status:'review',reasons:[reason]});
const text=x=>typeof x==='string'&&!!x.trim();
// These status values are scoped investigator attestations, not an automated
// interpretation of free text. Each row must be supported by local evidence.
const rules={
  coverage:{continuous:'yes',gap:'no',unverified:'unknown'},
  stage:{completed:'yes',excluded:'no',pending:'unknown','other-stage':'unknown',unverified:'unknown'},
  commit:{committed:'yes',aborted:'no',queued:'unknown',unverified:'unknown'},
  received:{'exact-receipt':'yes',excluded:'no','other-version':'unknown','other-transfer':'unknown',unverified:'unknown'},
  recoverable:{'verified-readback':'yes',unreadable:'no','wrong-version':'no','untested-copy':'unknown',unverified:'unknown'}
};

function checkStatus(k,a,r,refs){
  if(!Object.hasOwn(rules[k],r.status)||rules[k][r.status]!==a.outcome)return review('Unsupported '+k+' answer');
  if(!Array.isArray(r.exhibitIds)||!r.exhibitIds.length||r.exhibitIds.some(id=>!refs.includes(id)))return review('Missing cited status');
  if(!text(r.basis))return review('Missing interpretation basis');
  if(r.status==='excluded'&&r.complete!==true)return review('Exclusion requires a complete scoped history');
  if(k==='coverage'){
    const dimensions=['collection','retention','query','time'];
    const values=dimensions.map(key=>r.checks?.[key]);
    const decision=values.includes('gap')?'no':values.every(x=>x==='verified')?'yes':'unknown';
    if(!values.every(v=>['gap','verified','unverified'].includes(v))||decision!==a.outcome)return review('Incomplete or inconsistent coverage test');
  }
  if(k==='stage'&&a.outcome!=='unknown'&&r.authoritative!==true)return review('Missing stage history');
  if(k==='received'&&a.outcome==='yes'&&(!text(r.receiptId)||r.verified!==true))return review('Unverified receipt');
  if(k==='recoverable'&&a.outcome==='yes'&&(!text(r.readbackId)||r.versionCompared!==true))return review('Missing version readback');
  return {status:'pass',reasons:[]};
}

export function checkEvidence(graph,record,plan){
  const route=checkRoutes(graph,record,plan);
  if(route.status!=='pass')return route;
  return checkDeclaredResults(record,plan);
}

export function checkDeclaredResults(record,plan){
  const links=checkConclusions(record,plan);
  if(links.status!=='pass')return links;
  const entries=new Map(record.entries.map(e=>[e.id,e]));
  const retired=new Set(record.entries.map(e=>e.supersedes?.entryId).filter(Boolean));
  for(const a of record.entries){
    if(a.type!=='Assessment'||retired.has(a.id))continue;
    const v=entries.get(a.targetInstanceId),k=v.questionId.split(':').at(-1);
    if(!names.has(k)&&!Object.hasOwn(rules,k))continue;
    const r=a.metadata?.result,req=plan.visits[v.id];
    if(!r||!equal(r.window,v.timeContext)||Object.keys(v.subjectBindings).some(key=>v.subjectBindings[key]!==r[key]))
      return review('Missing or unbound '+k+' result');
    if(k==='distinct'&&req.targetCount!==r.target)return review('Wrong count threshold');
    const role={yes:'supports',no:'contradicts',unknown:'context'}[a.outcome];
    const refs=a.inputs.filter(i=>i.role===role&&!retired.has(i.entryId)).flatMap(i=>entries.get(i.entryId).evidenceRefIds??[])
      .filter(id=>!retired.has(id)).map(id=>entries.get(id).metadata.exhibitId);
    if(!refs.length||!refs.every(text))return review('Missing direct exhibits');
    const status=names.has(k)?checkResult(k,a.outcome,r,refs):checkStatus(k,a,r,refs);
    if(status.status!=='pass')return status;
    if(k==='inventory'){
      const set=new Set(r.manifest.memberIds);
      if(!equal(set,new Set(req.members)))return review('Changed roster');
      if(a.outcome==='yes'&&r.members.some(row=>!a.metadata.dispositions.some(x=>x.member===row.memberId&&x.result===row.answer)))
        return review('Dispositions disagree with member evidence');
    }
  }
  return {status:'pass',reasons:[]};
}
