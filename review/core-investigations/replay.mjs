import {readFileSync} from "node:fs";
import {join} from "node:path";
import {pathToFileURL} from 'node:url';
const dir = process.argv[2] || process.cwd();
const load = file => import(pathToFileURL(join(dir,file)));
const {validateBundle} = await load("core/v0.1.0-draft.1/index.mjs");
const {checkComposition} = await load("examples/investigations/v2/composition.mjs");
const {replayResponses} = await load("examples/investigations/v2/response.mjs");
const get=(id,kind)=>JSON.parse(readFileSync(join(dir,'examples/investigations/v3',id+'.'+kind+'.json')));
const suffix=id=>id.split(':').at(-1);
const ids=['soc-signin','workload-cloud-egress','attachment-host-tool','parallel-followup','cloud-review'];
let qs=new Set(), paths=new Set(), observations=0, unavailable=0;
async function run(id,label,edit=()=>{},policy=id){
  let b=get(id,'bundle'), p=get(policy,'layers');
  let {entries}=b.record;
  let entry=name=>entries.find(e=>suffix(e.id)===name);
  edit(entry,p,entries);
  let def=JSON.parse(b.definitions[0].content);
  checkComposition(b,p);
  let historical=await validateBundle(b);
  let view={mode:'current',selectionDecisionIds:[entries.findLast(e=>e.disposition==='handoff').id]};
  let current=await validateBundle({...b,record:{...b.record,view}});
  let preview=replayResponses(b.record,def,p);
  let result={label,id,policy,historical:historical.status,current:current.status,unresolved:current.unresolvedReviews?.map(r=>suffix(r.entryId)),proposals:preview.matches.map(m=>m.ruleId+' '+m.status),pending:preview.pending.map(t=>t.ruleId)};
  if (label==='baseline'){
    for(let e of entries){
      if(e.type==='QuestionInstance')qs.add(e.questionId);
      for(let s of e.selections||[])paths.add(s.transitionId);
      if(e.type==='Observation')observations++;
      if(e.type==='EvidenceReference'&&e.availability==='unavailable')unavailable++;
    }
  }
  console.log(JSON.stringify(result));
}
for(let id of ids) await run(id,'baseline');
console.log({observations,unavailable,questions:qs.size,transitions:paths.size});
await run('workload-cloud-egress','explicitly choose forwarding policy',undefined,'soc-signin');
await run('cloud-review','explicitly choose parallel policy',undefined,'parallel-followup');
await run('workload-cloud-egress','same subject different activity',e=>{
  const approval=e('instance-4');
  for(let field of ['subjectBindings','parameterBindings']) approval[field].activity='urn:example:retention-change';
  const statement='The specified ticket concerns a different object and does not cover this retention change.';
  e('assessment-4').rationale=e('observation-4').statement=e('evidence-4').description=statement;
});
await run('soc-signin','yes without supporting evidence', e=>{
  Object.assign(e('assessment-1'), {inputs:[],zeroInputsReason:'Unsupported analyst assumption.'});
});
await run('parallel-followup','omit unresolved branch in handoff', e=>{
  e('assessment-9').inputs=e('assessment-9').inputs.filter(x=>suffix(x.entryId)!=='assessment-5');
  e('decision-9').selectedInputIds=e('decision-9').selectedInputIds.filter(x=>suffix(x)!=='assessment-5');
});
await run('cloud-review','handoff points to unrelated assessment', e=>{
  e('decision-5').selectedAssessmentId=e('assessment-3').id;
});
await run('cloud-review','Q4 semantic fingerprint changed', (_,p)=>{
  p.layers.find(l=>l.id==='company').rules[0].source.questionSha256='0'.repeat(64)
});
await run('workload-cloud-egress','withdraw ticket interpretation after handoff', (e,p,entries)=>{
  const old=e('observation-4');
  entries.push({...old,id:'urn:example:observation-4-revision',recordedAt:'2026-10-13T09:01:00.000Z',statement:'The ticket scope could not be read reliably.',supersedes:{entryId:old.id, reason:'Correction to the scope transcription.'}});
});
