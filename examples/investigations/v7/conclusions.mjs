// Run checkConclusions(record, plan) after validateBundle, checkComposition and
// checkRoutes on the same full history. Keep the review plan separately.
// Example, with interval a bounded visit window and a1, v1 local entry IDs:
//   const claim = {claimId:'C1', proposition:'The item arrived.', outcome:'yes',
//                  scope:{subject, interval}};
//   plan.conclusions = [{...claim, inputs:[{entryId:a1, role:'supports',
//     expectedOutcome:'yes', visitId:v1, exhibitIds:['E1']}]}];
//   record.metadata.conclusions = [{...claim, recordedAt,
//     inputs:[{entryId:a1, role:'supports'}]}];
// Each local EvidenceReference identifies its exhibit in metadata.exhibitId.
// For a join, scope.subject may list the subjects of several visits. Their
// intervals must fit inside the claim interval. Optional independent:[['E1','E2']]
// on a planned claim requires separate origins for just those direct exhibits.
// Yes needs a supporting premise, No a contradicting premise. An Unknown
// assessment supplies context only. Direct observation roles are relative to
// the assessed question, while premise roles are relative to the claim.
// These checks bind assertions. A reviewer still judges the text and provenance.
import {isDeepStrictEqual as equal} from 'node:util';

const roles=new Map([['yes','supports'],['no','contradicts'],['unknown','context']]);
const text=x=>typeof x==='string' && !!x.trim();
const distinct=ids=>Array.isArray(ids) && ids.length>0 && ids.every(text) && new Set(ids).size===ids.length;
const review=reason=>({status:'review',reasons:[reason]});
const time=r=>Date.parse(r?.recordedAt);
const bounded=t=>t?.status==='bounded' && Date.parse(t.start)<Date.parse(t.end);

function index(rows,key){
  if(!Array.isArray(rows)||!distinct(rows.map(row=>row?.[key])))return;
  return new Map(rows.map(row=>[row[key],row]));
}

// A later review or correction also affects assessments citing the changed
// evidence indirectly. Route checks already require inputs to precede users.
function inactive(entries){
  const retired=new Set(entries.map(e=>e.supersedes?.entryId).filter(Boolean));
  for(const e of entries){
    if(e.type==='Decision'&&!retired.has(e.id)&&['withdrawn','unresolved','revised'].includes(e.disposition))
      for(const id of e.reviewedEntryIds??[])retired.add(id);
  }
  for(const e of entries){
    if(e.type==='Observation'&&e.evidenceRefIds?.some(id=>retired.has(id)))retired.add(e.id);
    if(e.type==='Assessment'&&(retired.has(e.targetInstanceId)||e.inputs?.some(i=>retired.has(i.entryId))))
      retired.add(e.id);
  }
  return retired;
}

function separate(group,exhibits){
  if(!distinct(group)||group.length<2)return false;
  const owners=new Map();
  for(const id of group){
    if(!exhibits.has(id))return false;
    for(const ref of exhibits.get(id)){
      const {materialId,recordId,sourceFamily}=ref.metadata;
      for(const [key,value] of Object.entries({materialId,recordId,sourceFamily,
          digest:ref.integrity?.digest,locator:ref.locator})){
        if(!text(value))continue;
        const fingerprint=key+'='+value;
        if(owners.has(fingerprint)&&owners.get(fingerprint)!==id)return false;
        owners.set(fingerprint,id);
      }
    }
  }
  return true;
}

export function checkConclusions(record,plan){
  const entries=index(record?.entries,'id');
  if(!entries||record.completeness?.exchangeScope!=='full'||!plan?.visits||
      !text(plan.investigationId)||plan.investigationId!==record.investigationId)
    return review('Expected a full record with unique entries and a matching visit plan');
  const expected=index(plan.conclusions,'claimId'),actual=index(record.metadata?.conclusions,'claimId');
  if(!expected||!actual||expected.size!==actual.size)return review('Missing, extra or duplicate conclusions');
  const retired=inactive(record.entries);
  const active=id=>!retired.has(id)&&entries.get(id);
  for(const [id,want] of expected){
    const claim=actual.get(id),fail=why=>review(id+' '+why);
    if(!claim||!text(want.proposition)||want.proposition!==claim.proposition||
       !roles.has(want.outcome)||claim.outcome!==want.outcome)return fail('missing or changed proposition or outcome');
    const {subject,interval}=want.scope??{};
    const subjects=Array.isArray(subject)?subject:[subject];
    if(!equal(want.scope,claim.scope)||!distinct(subjects)||!bounded(interval)||
       !subjects.every(s=>record.scope?.subjectBoundary?.includes(s))||!(time(claim)<=time(record)))
      return fail('invalid scope or conclusion time');
    const needs=index(want.inputs,'entryId'),given=index(claim.inputs,'entryId');
    if(!needs||!given||needs.size!==given.size)return fail('missing, extra or duplicate premise');
    if(claim.outcome!=='unknown'&&!want.inputs.some(i=>i.role===roles.get(claim.outcome)))
      return fail('no premise for the declared outcome');
    const covered=new Set(),exhibits=new Map();
    for(const [key,p] of needs){
      const a=active(key),v=active(p.visitId),req=plan.visits[p.visitId];
      if(!equal(given.get(key),{entryId:key,role:p.role})||!['supports','contradicts','context'].includes(p.role)||
          !roles.has(p.expectedOutcome)||(p.expectedOutcome==='unknown'&&p.role!=='context')||
          a?.type!=='Assessment'||a.applicability?.status!=='applicable'||a.outcome!==p.expectedOutcome||
          a.targetInstanceId!==p.visitId||!(time(a)<time(claim)))return fail('invalid or stale assessment '+key);
      if(!req||v?.type!=='QuestionInstance'||v.questionId!==req.questionId||v.metadata?.eventId!==req.eventId||
          !equal(v.subjectBindings,req.subjects)||
          !subjects.includes(v.subjectBindings?.subject)||!bounded(v.timeContext)||!equal(v.timeContext,req.window)||
          !(Date.parse(interval.start)<=Date.parse(req.window.start)&&Date.parse(req.window.end)<=Date.parse(interval.end)))
        return fail('unplanned subject or interval at '+p.visitId);
      covered.add(v.subjectBindings.subject);
      const direct=[];
      for(const input of a.inputs){
        const o=active(input.entryId);
        if(o?.type==='Assessment')continue; // An earlier finding cannot supply direct evidence.
        if(o?.type!=='Observation'||o.metadata?.examinedFor!==v.id||o.metadata.eventId!==req.eventId||
           !equal(o.eventTime,v.timeContext)||!(time(v)<=time(o)&&time(o)<=time(a))||!distinct(o.evidenceRefIds))
          return fail('missing active visit observation at '+key);
        if(input.role!==roles.get(a.outcome))continue; // Preserve contrary/context inputs without counting them.
        for(const refId of o.evidenceRefIds){
          const ref=active(refId),m=ref?.metadata;
          if(ref?.type!=='EvidenceReference'||!(time(ref)<=time(o))||
              ![m?.exhibitId,m?.materialId,m?.recordId,m?.sourceFamily].every(text))
            return fail('missing active local exhibit at '+key);
          direct.push(m.exhibitId);
          if(!exhibits.has(m.exhibitId))exhibits.set(m.exhibitId,[]);
          exhibits.get(m.exhibitId).push(ref);
        }
      }
      if(!distinct(p.exhibitIds)||!distinct(direct)||!equal(new Set(direct),new Set(p.exhibitIds)))
        return fail('missing, duplicate or changed direct exhibits at '+key);
    }
    if(covered.size!==subjects.length)return fail('subject without a premise');
    if(want.independent!==undefined&&(!Array.isArray(want.independent)||
        !want.independent.every(group=>separate(group,exhibits))))return fail('missing independent origins');
  }
  return {status:'pass',reasons:[]};
}
