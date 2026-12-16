// The evidence custodian supplies the expected, externally committed scope.
// Discovery prompts do not establish an outcome. The exchange still needs full validation.
import {createHash} from 'node:crypto';
import {isDeepStrictEqual as same} from 'node:util';
import {instant} from '../v8/evidence.mjs';
import {digest,content,validateInvestigation} from './validate.mjs';
import {inspectJSON} from '../../../core/v0.1.0-draft.1/json.mjs';

const graph=JSON.parse(content);
const contract=graph.metadata.investigationRequirements;
const tests=new Map(graph.questions.map(q=>[q.id,q]));
const signals=new Map(contract.signals.map(s=>[s.id,s]));
const edges=new Map(graph.transitions.map(e=>[e.id,e]));
const conditional=contract.materialOccurrence.map(({edge,basis})=>({edge:edges.get(edge),basis}));
const text=x=>typeof x==='string'&&!!x.trim()&&x.trim()===x;
const unique=xs=>Array.isArray(xs)&&xs.every(text)&&xs.length===new Set(xs).size;
const hash=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
const require=(ok,message)=>{if(!ok)throw Error(message)};
const exact=(o,keys)=>o&&typeof o==='object'&&!Array.isArray(o)&&same(Object.keys(o).sort(),keys.split(' ').sort());
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==='object'?
  Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
export function commitment(value){
  inspectJSON(value);
  return createHash('sha256').update(JSON.stringify(canonical(value))).digest('hex');
}
export const signalGuide=()=>structuredClone(contract.signals);
const roles={yes:'supports',no:'contradicts',unknown:'context'};

function scopeFor(questionId,eventId,bindings,window){
  const test=tests.get(questionId);
  require(test&&text(eventId),'Missing test or event');
  const fields=Object.keys(test.parameters).filter(k=>k!=='window');
  require(exact(bindings,fields.join(' '))&&Object.values(bindings).every(text),'Incomplete or extra subject bindings');
  require((exact(window,'start end status')||exact(window,'start end status precision')&&text(window.precision))&&
    window.status==='bounded'&&[window.start,window.end].every(x=>text(x)&&/(Z|[+-]\d\d:\d\d)$/.test(x))&&
    instant(window.start)<=instant(window.end),'Invalid or unbounded interval');
  return {questionId,eventId,bindings,window};
}

// All revisions are retained. A new event or time range creates a distinct question.
function evaluate(manifest){
  inspectJSON(manifest);
  const {pin,investigationId,events}=manifest;
  require(exact(manifest,'pin investigationId events')&&pin===digest&&text(investigationId)&&Array.isArray(events)&&events.length,'Missing versioned requirement history');
  const active=new Map(),seen=new Set(),due=new Map(),excluded=new Map(),revoked=new Set();
  for(const event of events){
    const {kind,id}=event;
    require(text(id)&&!seen.has(id),'Missing or repeated event ID');
    seen.add(id);
    if(kind==='source'||kind==='alert'){
      require(exact(event,'kind id sha256 withdraws')&&hash(event.sha256)&&unique(event.withdraws),'Invalid source declaration');
      for(const old of event.withdraws){
        require(active.has(old)&&active.get(old).kind===kind,'Missing or superseded source');
        require(active.get(old).sha256!==event.sha256,'Correction repeats the original bytes');
        revoked.add(kind+':'+active.get(old).sha256);
        active.delete(old);
      }
      require(!revoked.has(kind+':'+event.sha256),'Copy of withdrawn material');
      active.set(id,event);
      continue;
    }
    require(text(event.reason)&&unique(event.sources)&&event.sources.length&&event.sources.every(s=>active.has(s)),
      'Record a reason and the current source of the obligation or exception');
    if(kind==='exception'){
      require(exact(event,'kind id reason sources obligation review')&&due.has(event.obligation)&&hash(event.review)&&
        event.sources.every(s=>active.get(s).kind==='source'),'Missing independently reviewed scope exception');
      const previous=excluded.get(event.obligation);
      require(!previous||!previous.sources.every(s=>active.has(s)),'Duplicate active exclusion');
      excluded.set(event.obligation,event);
      continue;
    }
    const named=kind==='signal';
    require((named&&exact(event,'kind id reason sources signal scopes'))||
      ((kind==='question'||kind==='occurrence')&&exact(event,'kind id reason sources questionId scopes')),'Unexpected trigger');
    if(kind==='occurrence')require(conditional.some(r=>r.edge.sourceQuestionId===event.questionId),
      'Occurrence requires a primary event question');
    const list=named?signals.get(event.signal)?.targets:[event.questionId];
    require(list&&exact(event.scopes,list.join(' ')),'Provide the complete set of scoped questions');
    for(const questionId of list){
      const {bindings,eventId,window}=event.scopes[questionId];
      require(exact(event.scopes[questionId],'bindings eventId window'),'Unexpected scope field');
      const scope=scopeFor(questionId,eventId,bindings,window);
      const key=commitment(scope);
      const item=due.get(key)??{key,scope,prompt:tests.get(questionId).prompt,origins:[]};
      item.origins.push({id,kind,signal:event.signal??null,reason:event.reason,sources:event.sources});
      due.set(key,item);
    }
  }
  require(due.size,'A blank obligations list cannot establish completion');
  for(const item of due.values()){
    // No obligation silently disappears, even if its trigger was corrected.
    item.triggerActive=item.origins.some(o=>o.sources.every(s=>active.has(s)));
    const exclusion=excluded.get(item.key);
    item.exception=exclusion&&exclusion.sources.every(s=>active.has(s))?exclusion:null;
  }
  for(const e of active.values())require(!revoked.has(e.kind+':'+e.sha256),'Active copy of withdrawn material');
  return {active,due};
}

export function questionsDue(manifest){
  return structuredClone([...evaluate(manifest).due.values()]);
}

// Resolve citations backwards. An earlier navigation choice alone is never proof.
function trace(entries,assessment,active){
  const index=new Map(entries.map((e,i)=>[e.id,{e,i}]));
  const retired=new Set(entries.map(e=>e.supersedes?.entryId).filter(Boolean));
  const stack=[[assessment,entries.length]],seen=new Set(),sources=new Set();
  while(stack.length){
    const [key,limit]=stack.pop();
    const item=index.get(key);
    require(item&&item.i<limit&&!retired.has(key),'Missing, stale or circular support');
    if(seen.has(key))continue;
    seen.add(key);
    const {e,i}=item;
    if(e.type==='EvidenceReference'){
      const id=e.metadata.exhibitId;
      const source=active.get(id);
      require(source?.kind==='source'&&source.sha256===e.metadata.sourceSha256,'Evidence absent, changed, superseded or alert-only');
      sources.add(id);
    }else if(e.type==='Assessment'){
      require(e.inputs.length&&e.inputs.some(input=>input.role===roles[e.outcome]),'No direct support');
      for(const input of e.inputs)stack.push([input.entryId,i]);
    }else{
      require(e.type==='Observation'&&e.evidenceRefIds.length,'Unsupported proof node');
      for(const ref of e.evidenceRefIds)stack.push([ref,i]);
    }
  }
  require(sources.size,'Missing evidence');
  return {sources:[...sources].sort(),trail:[...seen].sort()};
}

// Apply only when the material issue concerns occurrence, not the narrower existence of a record.
// Read the validated primary answer from the exchange. A trigger is not an outcome or supporting proof.
function activate(due,record,active){
  const entries=new Map(record.entries.map(e=>[e.id,e]));
  const retired=new Set(record.entries.map(e=>e.supersedes?.entryId).filter(Boolean));
  const items=[...due.values()].filter(item=>!item.exception&&item.origins.some(o=>o.kind==='occurrence'));
  for(const item of items){
    const anchors=record.entries.filter(a=>{
      if(a.type!=='Assessment'||retired.has(a.id)||retired.has(a.targetInstanceId))return false;
      const v=entries.get(a.targetInstanceId);
      return v.questionId===item.scope.questionId&&v.metadata.eventId===item.scope.eventId&&
        same(v.subjectBindings,item.scope.bindings)&&same(v.timeContext,item.scope.window);
    });
    if(!anchors.length)continue;
    const anchor=anchors.at(-1);
    item.current=anchor.id;
    const next=conditional.find(x=>x.edge.sourceQuestionId===item.scope.questionId&&x.edge.guardOutcome===anchor.outcome);
    if(!next){
      require(anchor.outcome==='unknown','Missing conditional rule');
      continue;
    }
    const {bindings,eventId,window}=item.scope;
    const scope=scopeFor(next.edge.targetQuestionId,eventId,bindings,window);
    const key=commitment(scope);
    const added=due.get(key)??{key,scope,prompt:tests.get(scope.questionId).prompt,origins:[],exception:null,triggerActive:true};
    require(!added.exception,'Cannot exclude the prerequisite for an active event claim');
    added.triggerActive=true;
    item.followUp=key;
    added.lead={edge:next.edge.id,from:anchor.id};
    added.origins.push({kind:'observation',reason:next.basis,id:anchor.id,sources:trace(record.entries,anchor.id,active).sources});
    due.set(key,added);
  }
}

export async function reviewFindings(input,expected){
  try{
    require(exact(input,'record plan manifest report'),'Unexpected inspection fields');
    for(const part of Object.values(input))inspectJSON(part);
    const {record,plan,manifest,report}=structuredClone(input);
    require(hash(expected)&&commitment(manifest)===expected,'Requirement commitment mismatch');
    const {due,active}=evaluate(manifest);
    require(manifest.investigationId===record.investigationId,'Wrong investigation');
    const validation=await validateInvestigation(record,plan);
    if(validation.status!=='pass')return {status:'review',reasons:validation.reasons};
    activate(due,record,active);
    const entries=new Map(record.entries.map(e=>[e.id,e]));
    const conclusions=record.metadata.conclusions;
    const claims=new Map(conclusions.map(c=>[c.claimId,c]));
    require(Array.isArray(report)&&unique(report.map(f=>f.key))&&unique(report.map(f=>f.claimId))&&
        claims.size===conclusions.length&&claims.size===report.length,'Provide one declaration per material conclusion');
    const findings=[];
    const resolved=new Set();
    for(const f of report){
      require(exact(f,'key claimId assessmentId reason')&&text(f.reason),'State the finding and its evidence basis');
      const item=due.get(f.key),claim=claims.get(f.claimId),answer=entries.get(f.assessmentId);
      require(item&&!item.exception&&claim&&answer?.type==='Assessment','Unexpected or excluded finding');
      const visit=entries.get(answer.targetInstanceId);
      require(visit?.type==='QuestionInstance'&&item.triggerActive,'Reassess the corrected material issue');
      require(!item.current||answer.id===item.current,'Reassess the current event record');
      if(item.lead){
        const lead=plan.visits[visit.id].lead;
        require(lead?.edge===item.lead.edge&&lead.from===item.lead.from,'Missing same-event prerequisite');
      }
      const scope=scopeFor(visit.questionId,visit.metadata.eventId,visit.subjectBindings,visit.timeContext);
      require(same(scope,item.scope),'Changed event, test, subject or interval');
      const question=tests.get(visit.questionId);
      require(claim.outcome===answer.outcome&&claim.inputs.some(x=>x.entryId===answer.id&&x.role===roles[answer.outcome]),
        'Missing direct verdict on the declared claim');
      require([question.prompt,question.proposition].includes(claim.proposition)&&
        same(claim.scope.interval,scope.window)&&claim.scope.subject===scope.bindings.subject,
        'Use the scoped Core proposition without widening its meaning');
      const paths=claim.inputs.map(x=>trace(record.entries,x.entryId,active));
      const proof=Object.fromEntries(['sources','trail'].map(k=>[k,[...new Set(paths.flatMap(x=>x[k]))].sort()]));
      const expectedClaim=plan.conclusions.find(c=>c.claimId===claim.claimId);
      for(const set of expectedClaim.independent??[]){
        require(new Set(set.map(id=>active.get(id)?.sha256)).size===set.length,
          'Copies do not count as separate origins');
      }
      const policy=question.metadata.findingPolicy;
      const pause=answer.metadata?.pause;
      if(answer.outcome==='unknown')require(text(pause?.gap)&&text(pause?.reopen),'Unresolved without a reopening condition');
      findings.push({...f,scope,outcome:answer.outcome,...proof,
        statement:claim.proposition,limit:policy[answer.outcome],
        ...(pause?{gap:pause.gap,reopen:pause.reopen}:{})});
      resolved.add(f.key);
    }
    const items=[...due.values()];
    const missing=items.filter(v=>!v.exception&&!resolved.has(v.key));
    const exclusions=items.filter(v=>v.exception);
    const byKey=new Map(findings.map(f=>[f.key,f]));
    const occurrences=items.filter(v=>!v.exception&&v.origins.some(o=>o.kind==='occurrence')).map(v=>{
      const primary=byKey.get(v.key),check=byKey.get(v.followUp);
      // A failed record validation or incomplete search never determines the event.
      const ready=!!primary&&check?.outcome==='yes';
      const limit=!ready?'Keep occurrence unresolved.':primary.outcome==='yes'?
        'Review the verified match within the stated scope.':'Review exclusion within the covered interval only.';
      return {key:v.key,followUp:v.followUp??null,match:primary?.outcome??null,
        check:check?.outcome??null,requiresFurtherEvidence:!ready,limit};
    });
    return {status:missing.length?'review':'accounted',requirements:expected,findings,missing,exclusions,occurrences,
      reasons:missing.map(v=>'Missing direct answer for '+v.prompt+' ('+v.scope.eventId+')')};
  }catch(error){
    return {status:'review',reasons:[String(error.message)]};
  }
}
