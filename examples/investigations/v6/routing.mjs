// Supplement to historical validateBundle and checkComposition. Supply the
// independent review plan, never a list inferred from the answer being checked.
import {isDeepStrictEqual as equal} from 'node:util';
import {checkRoutes as branches} from '../v4/routing.mjs';

const text=x=>typeof x==='string' && !!x.trim();
const unique=values=>values.every(text) && values.length===new Set(values).size;
const sourceRule=q=>q?.metadata.source?.references?.[0]?.rule;
const id=s=>'urn:orcira:core:'+s;
const sameScope=(a,b)=>a && b && equal(a.subjectBindings,b.subjectBindings) &&
  equal(a.timeContext,b.timeContext) && a.metadata.eventId===b.metadata.eventId;
const sameRecord=(a,b)=>a && b && a.metadata.recordId===b.metadata.recordId &&
  a.metadata.sourceFamily===b.metadata.sourceFamily;
const asSet=x=>[...x].sort();

// plan.visits is keyed by visit ID. It sets the question, subject, time, selected
// record, earlier findings and any incoming link before adjudicating the answer.
export function checkRoutes(graph, record, plan) {
  if(graph.version!=='4.0.0-draft.6')return {status:'review',reasons:['Missing matching review plan']};
  return checkVisitPlan(graph,record,plan);
}

// Reusable mechanics. Each version's entry point enforces its own definition.
export function checkVisitPlan(graph,record,plan) {
  const error=msg=>({status:'review',reasons:[msg]});
  if (!plan?.visits || plan.version!==graph.version ||
      plan.investigationId!==record.investigationId) return error('Missing matching review plan');
  const {reasons}=branches(graph,record);
  if (reasons.length) return {status:'review',reasons};
  const questions=new Map(graph.questions.map(q=>[q.id,q]));
  const routes=new Map(graph.transitions.map(t=>[t.id,t]));
  const seen=new Map(), used=new Set(), material=new Map(), assessed=new Map(), support=new Map();
  const retired=new Set(record.entries.map(r=>r.supersedes?.entryId).filter(Boolean));
  const active=k=>!retired.has(k) && seen.get(k);
  const instance=a=>active(a?.targetInstanceId);
  let time=-Infinity;
  for(const r of record.entries){
    const issue=what=>reasons.push(r.id+' '+what);
    const stamp=Date.parse(r.recordedAt);
    if(!(stamp>=time)) issue('history out of order');
    time=stamp;
    if(r.type==='QuestionInstance'){
      const req=plan.visits[r.id], q=questions.get(r.questionId), m=r.metadata;
      if(!req || !m || req.questionId!==r.questionId || !equal(req.subjects,r.subjectBindings) ||
        !equal(req.window,r.timeContext) || !equal(req.context,m.context) ||
        !['eventId','recordId','sourceFamily'].every(k=>text(m[k])&&m[k]===req[k]))
        return error('Missing or mismatched question, event, subject, record, origin or interval at '+r.id);
      used.add(r.id);
      if((q.metadata.requiredContext??[]).some(k=>!text(m.context?.[k])))issue('missing required context');
      if(q.id===id('inventory')){
        const list=req.members;
        if(!Array.isArray(list)||!list.length||!unique(list)||!equal(list,m.members))issue('missing bounded inventory');
      }
      const resume=m.resume??{};
      if(Object.keys(resume).length && r.origin.kind!=='entry')issue('transition cannot supply a resume');
      const keys=r.origin.kind==='entry' ? (q.metadata.resumePrerequisites??[]) : [];
      if(!equal(asSet(Object.keys(resume)),asSet(keys)))issue('wrong resume requirements');
      const proofs=Object.values(resume).flat();
      if(!unique(proofs))issue('duplicate resume proof');
      for(const a of proofs){
        const previous=instance(active(a));
        if(!sameScope(previous,r)||!sameRecord(previous,r))issue('wrong resume event, record or origin');
      }
      if(r.origin.kind==='transition'){
        const decision=active(r.origin.originDecisionId);
        const parent=instance(active(decision?.selectedAssessmentId));
        const selection=decision?.selections?.find(s=>s.targetInstanceId===r.id);
        const edge=routes.get(selection?.transitionId);
        if(!edge || !parent || !req.lead || req.lead.edge!==edge.id ||
           req.lead.from!==decision.selectedAssessmentId || !text(req.lead.reason))return error('missing declared lead to '+r.id);
        if(edge.metadata.scopeRule==='same-event'&&!sameScope(parent,r))issue('event drift on same-event lead');
        if(edge.metadata.scopeRule==='linked-scope'){
          const basis=active(req.lead.basis);
          if(basis?.type!=='Observation' || !decision.selectedInputIds.includes(basis.id) ||
             basis.metadata?.examinedFor!==parent.id ||
             !basis.metadata?.links?.some(k=>k.target===r.id && k.transition===edge.id && k.eventId===m.eventId &&
               equal(k.subjects,r.subjectBindings)&&equal(k.interval,r.timeContext)) ||
             !basis.evidenceRefIds?.some(x=>active(x)?.type==='EvidenceReference'))issue('missing documented scope link');
        }
        if(sourceRule(q)==='primary-validation' && !sameRecord(parent,r))issue('wrong primary record');
        if(sourceRule(q)==='independent-validation'){
          const prior=edge.metadata.requiresIndependentMatch;
          const a=prior?active(req.lead.independentMatch):active(decision.selectedAssessmentId);
          const match=instance(a);
          if(!match || a.type!=='Assessment' || a.outcome!=='yes' || !sameScope(match,r) || !sameRecord(match,r) ||
              (prior && (match.questionId!==prior || m.sourceFamily===parent.metadata.sourceFamily ||
                !decision.selectedInputIds.includes(a.id))))issue('missing prior independent match');
        }
      }else if(req.lead)issue('unselected lead');
    }
    if(r.type==='Assessment'){
      const visit=instance(r);
      if(!visit)return error('missing active visit');
      const req=plan.visits[visit.id], q=questions.get(visit.questionId), meta=visit.metadata;
      const role={yes:'supports',no:'contradicts',unknown:'context'}[r.outcome];
      if(!unique(r.inputs.map(i=>i.entryId)))issue('duplicate input');
      const required=req.findings;
      if(!Array.isArray(required)||!unique(required.map(f=>f.entryId)))return error('missing or duplicate finding requirements');
      const expected=new Set(required.map(f=>f.entryId));
      for(const f of required){
        const a=active(f.entryId);
        if(a?.type!=='Assessment'||!r.inputs.some(i=>i.entryId===f.entryId&&i.role===f.role))
          issue('missing or altered required finding');
      }
      for(const a of [...Object.values(meta.resume??{}).flat(),req.lead?.independentMatch].filter(Boolean))
        if(!expected.has(a)||!r.inputs.some(i=>i.entryId===a&&i.role==='context'))issue('missing active proof dependency');
      const origins=new Set(),refs=new Set(),records=new Set();
      const seenHere=material.get(visit.questionId)??[];
      let fresh=false, coverage=false;
      for(const i of r.inputs){
        const o=active(i.entryId);
        if(o?.type==='Assessment'){
          if(!expected.has(o.id))issue('undeclared finding');
          continue;
        }
        if(o?.type!=='Observation' || o.metadata?.examinedFor!==visit.id ||
           o.metadata.eventId!==meta.eventId || !equal(o.eventTime,visit.timeContext) ||
           Date.parse(o.recordedAt)<Date.parse(visit.recordedAt) || !text(o.method) ||
           !text(o.statement) || !o.evidenceRefIds?.length){issue('missing visit-specific observation');continue}
        for(const k of o.evidenceRefIds){
          const e=active(k), family=e?.metadata?.sourceFamily;
          if(e?.type!=='EvidenceReference'||!text(family)||!text(e.metadata.materialId)||
             Date.parse(e.recordedAt)>Date.parse(o.recordedAt)){issue('invalid evidence reference');continue}
          if(i.role!==role)continue;
          const fingerprint=e.integrity?.digest || e.locator || e.metadata.materialId;
          if(r.outcome!=='unknown' && q.metadata.validatedBasisForDeterminateAnswer && !text(e.metadata.validationRef))
            issue('missing validation basis');
          if(records.has(e.metadata.recordId) && q.metadata.independentOriginsForDeterminateAnswer)issue('copied record');
          records.add(e.metadata.recordId);
          if(refs.has(fingerprint))issue('duplicated direct material');
          refs.add(fingerprint);
          if(!seenHere.some(p=>sameScope(p.visit,visit)&&p.refs.has(fingerprint)))fresh=true;
          if(o.metadata.completeCoverage===true && e.metadata.recordId===meta.recordId)coverage=true;
          if(e.metadata.recordId===meta.recordId&&family===meta.sourceFamily)origins.add(family);
          else if(text(e.metadata.recordId) && e.metadata.recordId!==meta.recordId && family!==meta.sourceFamily)
            origins.add(family);
        }
      }
      if(r.outcome!=='unknown' && sourceRule(q)==='independent-match'){
        const parent=instance(active(req.lead?.from));
        const earlier=support.get(req.lead?.from);
        if(!earlier || !parent || parent.metadata.sourceFamily===meta.sourceFamily ||
           parent.metadata.recordId===meta.recordId || [...refs].some(k=>earlier.has(k)))
          issue('a copy cannot establish an independent match');
      }
      support.set(r.id,refs);
      if(!fresh||!origins.has(meta.sourceFamily))issue('requires fresh direct evidence with the selected role and origin');
      if(r.outcome!=='unknown' && origins.size<(q.metadata.independentOriginsForDeterminateAnswer??1))
        issue('missing separately originating records');
      if(q.metadata.requiresCoverageForYes&&r.outcome==='yes'&&!coverage)issue('exclusion needs an affirmative coverage basis');
      if(q.id===id('inventory')&&r.outcome==='yes'){
        const members=r.metadata?.dispositions??[];
        if(!Array.isArray(members)||members.some(x=>!['yes','no'].includes(x.result))||
          !equal(asSet(members.map(x=>x.member)),asSet(req.members??[])))issue('incomplete member findings');
      }
      seenHere.push({visit,refs});
      material.set(visit.questionId,seenHere);
      assessed.set(visit.id,r.id);
    }
    if(r.type==='Decision'&&r.targetInstanceId){
      if(r.disposition==='handoff'||assessed.get(r.targetInstanceId)!==r.selectedAssessmentId||
         !r.selectedInputIds?.includes(r.selectedAssessmentId)||!unique(r.selectedInputIds)||
         r.selectedInputIds.some(k=>!active(k)))issue('invalid active decision inputs');
    }
    seen.set(r.id,r);
  }
  if(!equal(asSet(used),asSet(Object.keys(plan.visits))))reasons.push('missing planned visit');
  return {status:reasons.length?'review':'pass',reasons};
}
