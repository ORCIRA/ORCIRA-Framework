// Offer specific Core follow-ups from an already validated history. No state
// changes. The receiver still checks each new visit and every cited exhibit.
import {isDeepStrictEqual as equal} from 'node:util';
import {content,digest,validateInvestigation} from './validate.mjs';

const graph=JSON.parse(content);
const questions=new Map(graph.questions.map(q=>[q.id,q]));
const types={
  'matching-record':new Set(['primary-match','independent-match','restored-event-match']),
  'validated-event':new Set(['primary-validation','independent-validation','restored-provenance','restored-corroboration'])
};
const fields=q=>Object.keys(q.parameters).filter(k=>k!=='window').sort();
const resume=graph.entryQuestionIds.map(k=>questions.get(k)).filter(q=>q.metadata.resumePrerequisites?.length);

// Pure selector for a trusted prefix. An entry can require more than one proof.
// Return candidates grouped by rule, never synthesize a lead from a match alone.
export function eligibleResumes(entries,anchorId){
  const idx=new Map(entries.map(x=>[x.id,x]));
  const retired=new Set(entries.map(x=>x.supersedes?.entryId).filter(Boolean));
  const live=id=>retired.has(id)?undefined:idx.get(id);
  const anchor=live(anchorId);
  if(anchor?.type!=='QuestionInstance'||anchor.definitionRef?.sha256!==digest)return [];
  const origin=questions.get(anchor.questionId);
  if(!origin)return [];
  const shape=fields(origin),m=anchor.metadata;
  const proofs=Object.fromEntries(Object.keys(types).map(k=>[k,[]]));
  for(const e of entries){
    if(e.type!=='Assessment'||e.outcome!=='yes'||!live(e.id))continue;
    const v=live(e.targetInstanceId);
    if(v?.type!=='QuestionInstance'||v.definitionRef?.sha256!==digest||
       !equal(v.subjectBindings,anchor.subjectBindings)||!equal(v.timeContext,anchor.timeContext)||
       !['eventId','recordId','sourceFamily'].every(k=>m[k]&&v.metadata[k]===m[k]))continue;
    const q=questions.get(v.questionId);
    if(q?.metadata.domain!==origin.metadata.domain)continue;
    const rule=q.metadata.source.references[0]?.rule;
    for(const [key,rules] of Object.entries(types))if(rules.has(rule))proofs[key].push(e.id);
  }
  return resume.filter(q=>q.metadata.domain===origin.metadata.domain&&equal(fields(q),shape)&&
    q.metadata.resumePrerequisites.every(k=>proofs[k]?.length)).map(q=>({
      id:q.id,prompt:q.prompt,requiredContext:[...(q.metadata.requiredContext??[])],
      candidates:Object.fromEntries(q.metadata.resumePrerequisites.map(k=>[k,[...proofs[k]]]))
    }));
}

// Quick navigation within an already validated history. Keep alternatives
// distinct under each label. Some have different follow-up routes.
export function navigation(entries,assessmentId,{topic}={}){
  const retired=new Set(entries.map(x=>x.supersedes?.entryId));
  const selected=entries.find(x=>x.type==='Assessment'&&x.id===assessmentId);
  const source=entries.find(x=>x.type==='QuestionInstance'&&x.id===selected?.targetInstanceId);
  if(!source||retired.has(selected.id)||retired.has(source.id))return {status:'review',reasons:['Missing active source']};
  const prior=new Set(entries.filter(v=>v.type==='QuestionInstance'&&!retired.has(v.id)&&
    equal(v.subjectBindings,source.subjectBindings)&&equal(v.timeContext,source.timeContext)&&
    v.metadata.eventId===source.metadata.eventId).map(v=>v.questionId));
  const leads=graph.transitions.filter(e=>e.sourceQuestionId===source.questionId&&e.guardOutcome===selected.outcome)
    .map(e=>({edge:e.id,id:e.targetQuestionId,prompt:questions.get(e.targetQuestionId).prompt,requirements:e.metadata}));
  const resumes=eligibleResumes(entries,source.id);
  const groups=new Map();
  for(const route of [...leads,...resumes]){
    const q=questions.get(route.id),m=q.metadata;
    const rule=m.source.references[0]?.rule??'';
    const specialty=rule.startsWith('restored-');
    const [label,stem]=q.prompt.split(' · ');
    const subject=specialty?label.split(' / ').at(-1):m.title;
    const groupId=specialty?m.domain+'/'+rule:q.id;
    if(!groups.has(groupId))groups.set(groupId,{id:groupId,question:stem??q.prompt,options:[]});
    const group=groups.get(groupId);
    let choice=group.options.find(o=>o.prompt===q.prompt);
    if(!choice){
      choice={topic:subject,prompt:q.prompt,routes:[]};
      group.options.push(choice);
    }
    choice.routes.push({...route,priorVisit:prior.has(q.id),evidence:m.usage,
      guidance:route.requirements?.guidance??null,
      prerequisite:route.requirements?.leadTest?route.requirements.leadBasis:null,
      requiredContext:m.requiredContext??[],needsValidationForYesOrNo:!!m.validatedBasisForDeterminateAnswer});
  }
  const rank=choice=>[
    Number(choice.routes.every(r=>r.priorVisit)),Number(choice.routes.every(r=>!r.edge)),
    Number(!!topic&&choice.topic!==topic),Number(choice.routes.every(r=>r.needsValidationForYesOrNo))
  ].join('');
  const compare=(a,b)=>rank(a).localeCompare(rank(b));
  for(const g of groups.values())g.options.sort(compare);
  const ordered=[...groups.values()].sort((a,b)=>compare(a.options[0],b.options[0]));
  return structuredClone({status:'pass',groups:ordered,autoSelect:false});
}

// Public entry point checks the complete submitted evidence before showing leads.
export async function nextQuestions(record,plan,assessmentId,options){
  const snapshot=structuredClone(record);
  const verdict=await validateInvestigation(snapshot,plan);
  if(verdict.status!=='pass')return verdict;
  return navigation(snapshot.entries,assessmentId,options);
}

// Screen a proposed follow-up before asking the next question. Both sides
// must identify the same investigated event or documented relationship.
// Unmatched identifiers are not an Unknown answer about the proposed target.
const transitions=new Map(graph.transitions.map(e=>[e.id,e]));
const text=v=>typeof v==='string'&&v.length>0&&v===v.trim();
export function screenLead(edgeId,source,observation){
  const edge=transitions.get(edgeId);
  const hold=reason=>({status:'unbound',reason});
  if(!edge||edge.sourceQuestionId!==source?.questionId||edge.guardOutcome!==source?.outcome||
      edge.targetQuestionId!==observation?.questionId)return hold('No matching source, result and target');
  const a=source.discriminator,b=observation.discriminator;
  if(![a,b].every(x=>x&&text(x.namespace)&&text(x.key)&&text(x.exhibitId)&&x.resolved===true))
    return hold('Resolve the issuing namespace and key in both observations');
  if(a.namespace!==b.namespace||a.key!==b.key)return hold('The observations identify different scopes');
  if(edge.metadata.scopeRule==='same-event'&&(!text(source.eventId)||source.eventId!==observation.eventId||
     !source.bindings||!source.window||!equal(source.bindings,observation.bindings)||!equal(source.window,observation.window)))
    return hold('The subject, event or time window changed');
  for(const s of [source,observation]){
    const q=questions.get(s.questionId);
    if(Object.keys(q.parameters).some(k=>k!=='window'&&!text(s.bindings?.[k])))return hold('Missing required subject');
  }
  const m=edge.metadata;
  if((m.retainBindings??[]).some(k=>source.bindings[k]!==observation.bindings[k])||
     Object.entries(m.bindingMap??{}).some(([l,r])=>source.bindings[l]!==observation.bindings[r]))
    return hold('A required identifier changed');
  if(m.scopeRule==='linked-scope'&&!text(observation.linkExhibitId))return hold('Identify the linking record');
  if(m.retainWindow&&(source.window?.status!=='bounded'||!equal(source.window,observation.window)))
    return hold('Keep the same bounded measurement interval');
  if(m.resourcePath&&source.bindings.resourceId!==observation.bindings.resourceId){
    const p=observation.resourcePath;
    if(!p||p.parentId!==source.bindings.resourceId||p.childId!==observation.bindings.resourceId||
       !['contains','governs'].includes(p.relation)||!text(p.exhibitId))return hold('Identify the resource relationship');
  }
  if(m.requiresIndependentMatch&&!text(observation.independentMatchId))return hold('Identify the independent match');
  return {status:'candidate',questionId:edge.targetQuestionId,requirement:m.leadBasis,guidance:m.guidance};
}

// Only present scoped choices. This filter consumes a validated history and
// separate observations. It never substitutes for the pinned receiver.
export async function scopedLeads(record,plan,assessmentId,proposals){
  const snapshot=structuredClone(record);
  const supplied=structuredClone(proposals);
  const menu=await nextQuestions(snapshot,plan,assessmentId);
  if(menu.status!=='pass')return menu;
  const a=snapshot.entries.find(e=>e.id===assessmentId);
  const v=snapshot.entries.find(e=>e.id===a.targetInstanceId);
  const byId=new Map(snapshot.entries.map(x=>[x.id,x]));
  const role={yes:'supports',no:'contradicts',unknown:'context'}[a.outcome];
  const exhibits=new Set(a.inputs.filter(x=>x.role===role).flatMap(x=>byId.get(x.entryId)?.evidenceRefIds??[])
    .map(k=>byId.get(k)?.metadata?.exhibitId).filter(text));
  const allowed=new Set(menu.groups.flatMap(g=>g.options.flatMap(o=>o.routes.map(r=>r.edge).filter(Boolean))));
  const view={status:'pass',candidates:[],unbound:[],autoSelect:false};
  for(const row of supplied){
    const {edge,discriminator,observation}=row;
    const source={questionId:v.questionId,outcome:a.outcome,bindings:v.subjectBindings,
      eventId:v.metadata.eventId,window:v.timeContext,discriminator};
    const result=!allowed.has(edge)?{status:'unbound',reason:'No active route'}:
      !exhibits.has(discriminator?.exhibitId)?{status:'unbound',reason:'Missing direct source exhibit'}:
      screenLead(edge,source,observation);
    view[result.status==='candidate'?'candidates':'unbound'].push({edge,...result});
  }
  return view;
}
