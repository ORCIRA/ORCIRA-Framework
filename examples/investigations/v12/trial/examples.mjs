// Fully controlled examples for checking the research contract. Never trial cases.
import {build,questions,byName} from '../fixtures.mjs';
import {exampleMeasure} from '../../v11/measures.mjs';
import {exampleAggregate} from '../../v10/totals.mjs';
import {digest} from '../validate.mjs';
import {commitment,questionsDue} from '../findings.mjs';

export const source=(id,withdraws=[],kind='source')=>({kind,id,withdraws,sha256:commitment(['test only',id])});
export function example(answer='yes',parallel=false){
  const key='urn:orcira:core:entity-count';
  const path=parallel?[byName.get('entity-count-yes-all-members')]:[];
  const {record,plan}=build('controlled',{root:key,path,end:answer});
  const events=[source('alert',[],'alert')];
  const manifest={pin:digest,investigationId:record.investigationId,events};
  const report=[];
  record.metadata={conclusions:[]};
  plan.conclusions=[];
  const entries=new Map(record.entries.map(e=>[e.id,e]));
  const visits=record.entries.filter(e=>e.type==='QuestionInstance');
  for(const [i,v] of visits.entries()){
    const req=plan.visits[v.id],b=v.subjectBindings,window=v.timeContext;
    const a=record.entries.find(e=>e.type==='Assessment'&&e.targetInstanceId===v.id);
    const o=entries.get(a.inputs[0].entryId),ref=entries.get(o.evidenceRefIds[0]);
    const exhibitIds=['E'+i],e=source(exhibitIds[0]);
    events.push(e);
    ref.metadata.exhibitId=e.id;
    ref.metadata.sourceSha256=e.sha256;
    const target=questions.get(v.questionId);
    const result=(i?exampleAggregate:exampleMeasure)(target.metadata.resultProfile,a.outcome,b,window,[ref]);
    a.metadata={result:{basis:'Grouped the supplied observations under the declared scope.',bindings:b,window,exhibitIds,facts:result}};
    req.result=structuredClone(a.metadata.result);
    if(a.outcome==='unknown'){
      a.metadata.pause={gap:'Member record missing',reopen:'Check the original roster when available',exhibitIds};
      req.pause=structuredClone(a.metadata.pause);
    }
    const claim={claimId:'C'+i,proposition:target.prompt,outcome:a.outcome,scope:{subject:b.subject,interval:window}};
    const input={entryId:a.id,role:({yes:'supports',no:'contradicts',unknown:'context'})[a.outcome]};
    record.metadata.conclusions.push({...claim,recordedAt:record.recordedAt,inputs:[input]});
    plan.conclusions.push(structuredClone({...claim,inputs:[{...input,visitId:v.id,expectedOutcome:a.outcome,exhibitIds}]}));
    const scope={bindings:structuredClone(b),eventId:v.metadata.eventId,window:structuredClone(window)};
    events.push({kind:i?'question':'signal',id:'task'+i,reason:'Resolve a scoped census claim',sources:['alert'],
      ...(i?{questionId:v.questionId}:{signal:'distinct-entities'}),scopes:{[v.questionId]:scope}});
    const item=questionsDue(manifest).at(-1);
    report.push({key:item.key,claimId:claim.claimId,assessmentId:a.id,reason:'Compare the supported roster with the stated claim.'});
  }
  return {record,plan,manifest,report};
}

export function occurrence(edge,answer,showFollowUp,followAnswer='unknown'){
  const key=edge.sourceQuestionId;
  const {record,plan}=build('event-'+key.split(':').at(-1),{root:key,path:showFollowUp?[edge]:[],
    end:showFollowUp?followAnswer:answer});
  const events=[source('initial',[],'alert')];
  const manifest={pin:digest,investigationId:record.investigationId,events};
  const report=[];
  record.metadata={conclusions:[]}; plan.conclusions=[];
  const entries=new Map(record.entries.map(e=>[e.id,e]));
  const visits=record.entries.filter(e=>e.type==='QuestionInstance');
  for(const [i,v] of visits.entries()){
    const a=record.entries.find(e=>e.type==='Assessment'&&e.targetInstanceId===v.id);
    const exhibits=[];
    for(const input of a.inputs){
      const observation=entries.get(input.entryId);
      if(observation.type!=='Observation')continue;
      for(const id of observation.evidenceRefIds){
        const ref=entries.get(id);
        const evidence=source('source-'+id);
        ref.metadata.exhibitId=evidence.id;
        ref.metadata.sourceSha256=evidence.sha256;
        events.push(evidence);exhibits.push(evidence.id);
      }
    }
    if(a.outcome==='unknown'){
      const pause={gap:'Records lack required coverage',reopen:'Verify coverage when complete source arrives',exhibitIds:exhibits};
      a.metadata={pause};
      plan.visits[v.id].pause=structuredClone(pause);
    }
    const scope={bindings:v.subjectBindings,eventId:v.metadata.eventId,window:v.timeContext};
    if(!i)events.push({kind:'occurrence',id:'event',questionId:key,reason:'The occurrence itself is material',
      sources:['initial'],scopes:{[key]:scope}});
    const claim={claimId:'claim-'+i,proposition:questions.get(v.questionId).prompt,outcome:a.outcome,
      scope:{subject:v.subjectBindings.subject,interval:v.timeContext}};
    const input={entryId:a.id,role:({yes:'supports',no:'contradicts',unknown:'context'})[a.outcome]};
    record.metadata.conclusions.push({...claim,recordedAt:record.recordedAt,inputs:[input]});
    plan.conclusions.push({...claim,inputs:[{...input,visitId:v.id,expectedOutcome:a.outcome,exhibitIds:exhibits}]});
    report.push({key:commitment({...scope,questionId:v.questionId}),assessmentId:a.id,claimId:claim.claimId,
                 reason:'Review the scoped source and retain the confidence boundary.'});
  }
  return {record,plan,manifest,report};
}
