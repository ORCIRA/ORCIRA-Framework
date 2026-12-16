// Offer specific Core follow-ups from an already validated history. No state
// changes. The receiver still checks each new visit and every cited exhibit.
import {isDeepStrictEqual as equal} from 'node:util';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {validateInvestigation} from './validate.mjs';

const bytes=readFileSync(new URL('./shared/core.definition.json',import.meta.url));
const digest=createHash('sha256').update(bytes).digest('hex');
const graph=JSON.parse(bytes);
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
