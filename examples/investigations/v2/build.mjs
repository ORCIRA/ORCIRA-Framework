import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { bindGraphRule } from './graph-rule.mjs';
import cloudChange from './cloud-change.rule.json' with {type:'json'};
import { buildCases } from '../build-cases.mjs';
import { caseSources, cloudScenario, cloudPlan } from '../v1/sources.mjs';
import { scenarios } from '../v1/scenarios.mjs';
import { routing } from '../v1/routes.mjs';

// In these new records a register entry is evidence. A local policy determines
// what to do with that evidence, but cannot supply an investigative answer.
function recordedApproval(subject, evidence) {
  return {
    title: 'Look for a matching approval',
    question: 'Does the approval register contain a matching entry for ' + subject + '?',
    evidence,
    criteria: {
      yes: 'A valid entry covers the same subject, operation, scope and time.',
      no: 'The complete register has no matching entry for this scope and time.',
      unknown: 'The register is incomplete, inaccessible or ambiguous.',
    },
    limitation: 'A missing entry alone cannot establish a policy violation or intent.',
  };
}
function plan(subject, evidence) {
  return {
    title: 'Check the response plan',
    question: 'Does the response plan identify ' + subject + ' and the proposed action?',
    evidence,
    criteria: {
      yes: 'The record names the affected subject and a specific proposed action.',
      no: 'The complete plan omits the subject or proposed action.',
      unknown: 'The plan is missing or its scope is unclear.',
    },
    limitation: 'A plan does not establish permission, execution or success.',
  };
}
const changes = {
  'soc-signin': {
    3: {evidence:'E3 · The mailbox log records the external rule at 08:47 UTC. The authenticated session identifier matches the sign-in log and both sources define it the same way.'},
    4: recordedApproval('the forwarding rule','E4 · The complete register for this mailbox and time contains no approval for this rule or destination.'),
    6: plan('the forwarding rule','E6 · The plan names the rule and session. It proposes removing the rule, ending the session and checking delivery.'),
    7: {evidence:'E7 · The review index includes E1–E6, the missing register entry, unresolved controller and delivery, unexamined accounts and the plan.'},
  },
  'workload-cloud-egress': {
    3: {evidence:'C3 · Runtime and gateway records match on process instance, connection endpoints, address translation and time.'},
    4: {
      title:'Compare the object with the ticket',
      question:'Does the ticket name this workload, restricted report and time?',
      evidence:'C4 · The complete ticket names the reporting workload and a different reference object. The restricted report is outside its scope.',
      criteria:{yes:'All three identifiers match the ticket.',no:'The ticket identifies a different object.',unknown:'The ticket or object identifiers are unavailable.'},
      limitation:'A scope mismatch leaves the reason for the read open.',
    },
    6: plan('the reporting workload','C6 · The plan proposes suspending the reporting workload and requesting destination records. It excludes other workloads.'),
  },
  'attachment-host-tool': {
    2: {evidence:'H2 · Both acquisition receipts identify the source bytes, hashing method, identical SHA-256 digests and equal sizes.'},
    6: recordedApproval('the upload request','H6 · The complete exception register contains no approval for this report, destination and time.'),
    8: plan('the finance workstation','H8 · The plan identifies the finance workstation and proposes isolating that workstation and pausing the upload request.'),
    9: {evidence:'H9 · The review retains H1–H8, both assessments of request content, the new receipt, unresolved delivery and the proposed response.'},
  },
  'parallel-followup': {
    4: {evidence:'P4 · Independent process-start and file digest receipts bind the process to the specific host.',limitation:'A process name alone cannot establish execution.'},
    7: recordedApproval('the external report request','P7 · The complete register has no approval for this request. A separate gateway receipt identifies a later sign-in by the reporting workload.'),
    9: {evidence:'P9 · The review includes P1–P8, both identity occurrences with separate subjects and times, the cloud finding, attachment gap and register search.'},
  },
  'cloud-review': {
    2: {
      title:'Check the source and time range',
      question:'Does the audit receipt identify the source and collection window?',
      evidence:'Receipt 17 identifies the audit log and its digest, the interval from 08:35 to 09:00 UTC, and a gap after 08:50.',
      criteria:{yes:'The receipt identifies the source and collection window.',no:'An authenticated receipt explicitly omits one or both fields.',unknown:'The receipt or its link to the log is missing.'},
      limitation:'A gap after 08:50 leaves later changes unresolved.',
    },
    3: {
      title:'Identify the resource environment',
      question:'Was the bucket in production at the time of the change?',
      evidence:'The production inventory is unavailable. No independent classification is available for the change window.',
      criteria:{yes:'A reliable inventory identifies the bucket as production at that time.',no:'A reliable inventory places the bucket outside production at that time.',unknown:'The classification is unavailable or ambiguous.'},
      limitation:'Request the classification for that time. The earlier change remains supported.',
    },
  },
};
const descriptions = {
  'soc-signin':'Trace a sign-in, an external mailbox rule, delivery evidence and the response plan.',
  'workload-cloud-egress':'Compare workload, storage and connection records. Check which data, if any, reached the destination.',
  'cloud-review':'Verify the change, check log coverage and identify the resource environment.',
};
export const cases = [...scenarios,cloudScenario].map(original=>{
  const id=original.id;
  const {sources:originalPins,layers,questions}=caseSources(original);
  const {graph,criteria,profiles}=originalPins;
  const steps=original.steps.map((step,index)=>{
    const update=changes[id][index+1];
    assert.ok(step.layer==='public'||update||step.layer==='vendor');
    const result={...step,...update,layer:'public',policyBound:false,response:false};
    if (id==='soc-signin' && index===2) {
      result.criteria={...result.criteria, unknown:'Session identifiers, field meanings or log provenance are unresolved.'};
    }
    if (step.layer==='company'||id==='cloud-review' && index>0) {
      questions[index]={relationship:'local',scope:'This example defines its own evidence test for this question.',references:[]};
    }
    return result;
  });
  const scenario={
    id, title:id==='cloud-review'?'A cloud resource change':original.title,
    description:descriptions[id]||original.description,
    purpose:descriptions[id]||original.purpose,
    domains:original.domains,subjectLabels:original.subjectLabels,steps,
  };
  // The two cloud follow-ups are new Core questions, not Q9001/Q9002.
  const plan = id==='cloud-review'
    ? {...cloudPlan, routes:cloudPlan.routes.map(route=>route.slice(0,3)),context:{2:[1],3:[1]}}
    : routing[id];
  return {scenario,plan,sources:{graph,criteria,...(profiles?{profiles}:{})},layers:[layers[0]],questions};
});

// Resolve display numbers only at authoring time. A deployed rule would
// reference the pinned definition and stable question ID, never a frame.
function task(id, kind, task, owner, mode='manual', approvalBy) {
  return {id,kind,task,owner,mode,...(approvalBy?{approvalBy}:{})};
}
export function describeLayers(scenario,definition,pin) {
  const q = n => scenario.steps[n-1].questionId ?? definition.questions.find(item=>item.metadata.displayId==='S'+n).id;
  const answer = (n,outcome) => ({questionId:q(n),event:'assessed',outcome});
  const examples = {
    'soc-signin': {
      collect: {1:'Collect sign-in time, account and session ID from the identity log.',3:'Match the session ID across the sign-in and mailbox logs.',5:'Request delivery receipts and check the mail log for gaps.'},
      methods: {call:'On-call directory',notify:'Team chat',draft:'Drafting assistant',convene:'Meeting service'},
      rules: () => [
        {id:'missing-approval',when:answer(4,'no'),actions:[
          task('alert','notify','Message Zac','Duty analyst','automatic'),
          task('prepare','draft','Draft a media response for review','Communications','assisted','Communications lead'),
          task('meet','convene','Open the war room','Incident lead','manual'),
        ]},
        {id:'plan-opened',when:{questionId:q(6),event:'entered'},actions:[
          task('escalate','call','Call the CISO','Incident lead'),
        ]},
      ],
    },
    'workload-cloud-egress': {
      collect:{2:'Collect the object-read event and token identifier.',3:'Match runtime connections to gateway records, including translated addresses.',5:'Look for a destination receipt that identifies the report.'},
      methods:{notify:'Team chat',review:'Change queue'},
      rules: () => [
        {id:'uncovered-read',when:answer(4,'no'),requires:[{questionId:q(2),outcome:'yes'}],actions:[
          task('alert','notify','Notify the report owner about the out-of-scope read','Duty analyst','automatic'),
        ]},
        {id:'workload-plan',when:answer(6,'yes'),actions:[
          task('review','review','Review the proposed suspension with the service owner','Incident lead','manual','Service owner'),
        ]},
      ],
    },
    'attachment-host-tool': {
      collect:{2:'Compare file size and SHA-256 digest from both acquisition receipts.',3:'Retrieve process-start records for the matching file and workstation.',4:'Compare endpoint and gateway records for the same request.'},
      methods:{request:'Evidence queue',severity:'Incident tracker',review:'Review queue',notify:'On-call service'},
      rules: () => [
        {id:'missing-content',when:answer(5,'unknown'),actions:[
          task('obtain','request','Request the missing upload receipt','Duty analyst'),
        ]},
        {id:'restricted-request',when:answer(5,'yes'),actions:[
          task('prioritize','severity','Mark the incident Critical','Incident lead','automatic'),
        ]},
        {id:'content-corrected',when:{...answer(5,'yes'),event:'revised',from:'unknown'},actions:[
          task('recheck','review','Recheck decisions based on the earlier unknown','Duty analyst'),
        ]},
        {id:'missing-exception',when:answer(6,'no'),actions:[
          task('alert','notify','Notify the data owner about the missing exception','Duty analyst','manual'),
        ]},
        {id:'isolation-plan',when:answer(8,'yes'),actions:[
          task('review','review','Review the proposed workstation isolation','Incident lead','manual','Response lead'),
        ]},
      ],
    },
    'parallel-followup': {
      collect:{2:'Collect the mailbox change and session identifier.',4:'Match the host and process identifiers to the file digest.',6:'Compare the process and network records for this connection.'},
      methods:{notify:'Team chat',review:'Review queue',call:'On-call directory'},
      rules: () => [
        {id:'priority-identity',when:answer(1,'yes'),context:{key:'account-class',value:'executive'},actions:[
          task('escalate','call','Call the executive support lead','Incident lead'),
        ]},
        {id:'exception-check',when:answer(7,'no'),actions:[
          task('alert','notify','Notify the application owner','Duty analyst','automatic'),
        ]},
        {id:'handoff-review',when:answer(9,'yes'),actions:[
          task('review','review','Assign the unresolved attachment check to the next shift','Shift lead'),
        ]},
      ],
    },
    'cloud-review': {
      collect:{2:'Check the export receipt for gaps. The gap starts after the recorded change.'},
      methods:{request:'Inventory queue',notify:'On-call service',review:'Change queue'},
      rules: () => [
        bindGraphRule(cloudChange,definition,
          readFileSync(new URL('../../../drafts/core/tensor.core.graph.json',import.meta.url)),
          readFileSync(new URL('../../../drafts/core/entry-evidence-criteria.json',import.meta.url))),
        {id:'classify',when:answer(3,'unknown'),actions:[
          task('request','request','Ask the resource owner to confirm the environment','Duty analyst','automatic'),
        ]},
        {id:'classification-overdue',when:{questionId:q(3),event:'unknownFor',minutes:30},actions:[
          task('alert','notify','Escalate to the SOC manager','Shift lead','automatic'),
        ]},
        {id:'production-review',when:answer(3,'yes'),actions:[
          task('review','review','Open a production change review','Cloud lead'),
        ]},
      ],
    },
  };
  const {collect,methods,rules}=examples[scenario.id];
  return {
    format:'orcira-response-layers',version:'1.0.0',definition:pin,
    layers:[
      {id:'vendor',owner:'Fictional vendor',name:scenario.id+'-tools',version:'2.0.0',
        annotations:Object.entries(collect).map(([n,text])=>({questionId:q(n),text})),methods},
      {id:'company',owner:'Fictional SOC',name:scenario.id+'-response',version:scenario.id==='cloud-review'?'2.1.0':'2.0.0',rules:rules()},
    ],
  };
}
if (import.meta.main) await buildCases(new URL('./',import.meta.url),'2.0.0',cases,describeLayers);
