import assert from 'node:assert/strict';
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
const cases = [...scenarios,cloudScenario].map(original=>{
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

// Each annotation describes assistance at an existing question. It owns no
// route, outcome, assessment, permission or execution record.
const overlays = {
  'soc-signin': {
    vendor:{1:'Collect sign-in time, account and session ID from the identity log.',3:'Match the session ID across the sign-in and mailbox logs.',5:'Request delivery receipts and check the mail log for gaps.'},
    company:{4:'MAIL-04 requires a recorded approval for external forwarding.',6:'MAIL-04 limits the response to the named session and rule. Verify who can authorize the plan before acting.'},
  },
  'workload-cloud-egress': {
    vendor:{2:'Collect the object-read event and token identifier.',3:'Match runtime connections to gateway records, including translated addresses.',5:'Look for a destination receipt that identifies the report.'},
    company:{4:'CLOUD-12 requires the ticket to cover the exact object.',6:'Check suspension authority for this workload under CLOUD-12. Broader changes require separate approval.'},
  },
  'attachment-host-tool': {
    vendor:{2:'Compare the file size and SHA-256 digest from both acquisition receipts.',3:'Retrieve process-start records for the matching file and workstation.',4:'Compare endpoint and gateway records for the same request.'},
    company:{6:'IR-07 requires an exception for this report and destination.',8:'Verify the responder’s authority under IR-07 before taking action on the named workstation.'},
  },
  'parallel-followup': {
    vendor:{2:'Collect the mailbox change and session identifier.',4:'Match the host and process identifiers to the file digest.',6:'Compare the process and network records for this connection.'},
    company:{7:'APP-09 requires an exception for this specific report request.',9:'Include the missing approval and outstanding evidence in the review queue.'},
  },
  'cloud-review': {
    vendor:{2:'Q9001 checks the export receipt and collection gaps. The gap starts after the recorded change.'},
    company:{3:'Q9002 applies the local review rule to production resources. Review remains undecided until classification is known.'},
  },
};
function describeLayers(scenario,definition,pin) {
  const original=[...scenarios,cloudScenario].find(s=>s.id===scenario.id);
  const {layers,sources}=caseSources(original);
  return {
    format:'orcira-example-annotations',version:'1.0.0',definition:pin,
    layers:layers.slice(1).map(layer=>({
      id:layer.id, owner:layer.owner, version:layer.version,
      ...(layer.id==='company'?{policy:sources.policy}:{}),
      annotations:Object.entries(overlays[scenario.id][layer.id]).map(([number,text])=>({
        questionId:definition.questions.find(q=>q.metadata.displayId==='S'+number).id,text,
      })),
    })),
  };
}
await buildCases(new URL('./',import.meta.url),'2.0.0',cases,describeLayers);
