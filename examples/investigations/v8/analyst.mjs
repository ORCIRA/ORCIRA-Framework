// Shared by the offline analyst desk and agent CLI. This is a compact map
// check, not the full receiver. One-based sources always point backwards.
function missingProofs(q,info,proofs){
  const proofTypes={'matching-record':['primary-match','independent-match','restored-event-match'],
    'validated-event':['primary-validation','independent-validation','restored-provenance','restored-corroboration']};
  return (info?.resumePrerequisites??[]).filter(key=>!proofs.some(k=>{
    const m=q.get(k)?.metadata;
    return m?.domain===info.domain&&proofTypes[key]?.includes(m?.source?.references?.[0]?.rule);
  }));
}

// Show eligible entries, then require the specific supporting visits in deps.
export function entryOptions(graph,run){
  const short=id=>id.split(':').at(-1);
  const q=new Map(graph.questions.map(x=>[short(x.id),x]));
  const proofs=run.steps.filter(s=>s.a==='yes').map(s=>s.q);
  return graph.entryQuestionIds.filter(id=>!missingProofs(q,q.get(short(id)).metadata,proofs).length);
}

export function inventoryCounts(rows){
  return {total:rows.length,distinct:new Set(rows.map(r=>r.member)).size,
    unresolved:rows.filter(r=>r.a==='unknown').length};
}

// Suggest a verifiable count in the submitted rows only. The analyst still
// checks the roster against its source and decides whether to save a finding.
export function rowFinding(step,n){
  const {total,distinct,unresolved}=inventoryCounts(step.rows);
  const missing=step.rows.filter(r=>r.a==='unknown').map(r=>r.member);
  const claim='Step '+n+' records Yes or No for '+(total-unresolved)+' of '+total+
    ' rows across '+distinct+' distinct IDs.'+(missing.length?' Unresolved rows include '+missing.join(', ')+'.':'');
  return {claim,a:'yes',via:[n],refs:[...step.refs]};
}

export function auditCase(graph,packet,run){
  const issues=[],visits=[],findings=[];
  const keys=new Set(packet.exhibits.map(e=>e.id));
  const short=id=>id.split(':').at(-1);
  const q=new Map(graph.questions.map(x=>[short(x.id),x]));
  const entries=new Set(graph.entryQuestionIds.map(short));
  const arrows=new Map(graph.transitions.map(e=>[JSON.stringify([short(e.sourceQuestionId),e.guardOutcome,short(e.targetQuestionId)]),e]));
  const text=s=>typeof s==='string'&&!!s.trim();
  const answer=a=>['yes','no','unknown'].includes(a);
  const unique=a=>Array.isArray(a)&&a.length===new Set(a).size;
  const earlier=(n,limit)=>Number.isInteger(n)&&n>0&&n<=limit;
  const cite=refs=>unique(refs)&&refs.length>0&&refs.every(id=>keys.has(id));
  const steps=Array.isArray(run?.steps)?run.steps:[];
  if(run?.id!==packet.id||(run?.version!=null&&run.version!==graph.version))issues.push('Case or version mismatch.');
  if(!Array.isArray(run?.steps)||!Array.isArray(run?.findings)||!Array.isArray(run?.stuck))issues.push('Expected steps, findings and obstacle lists.');
  let memberChecks=0,linked=0;
  for(const [idx,item] of steps.entries()){
    const s=item??{}, i=idx+1, faults=[], info=q.get(s.q)?.metadata, parent=steps[s.from-1];
    const deps=Array.isArray(s.deps)?s.deps:[];
    if(!info||!answer(s.a))faults.push('Choose a Core question and answer');
    if(!text(s.claim)||!text(s.why))faults.push('State the scoped claim and evidence basis');
    if(!cite(s.refs))faults.push('Cite local exhibits once each');
    if(!unique(s.deps)||deps.some(n=>!earlier(n,idx)))faults.push('Check earlier dependencies');
    const proofs=deps.filter(n=>earlier(n,idx)&&steps[n-1]?.a==='yes').map(n=>steps[n-1].q);
    const edge=arrows.get(JSON.stringify([parent?.q,parent?.a,s.q]));
    if(s.from===0){
      if(!entries.has(s.q))faults.push('Unavailable entry');
      for(const key of missingProofs(q,info,proofs))faults.push('Missing proof for '+key);
    }else if(!earlier(s.from,idx)||!edge)faults.push('No allowed move from that answer');
    else if(edge.metadata.requiresIndependentMatch&&!proofs.includes(short(edge.metadata.requiresIndependentMatch)))
      faults.push('Missing independent record match');
    const routeOK=faults.length===0;
    if(s.a==='unknown'&&(!text(s.gap)||!text(s.reopen)||s.gap.trim()===s.reopen.trim()))faults.push('State the missing fact and what would reopen the lead');
    let rowCount=0;
    if(s.q==='inventory'){
      const rows=Array.isArray(s.rows)?s.rows:[];
      if(!rows.length)faults.push('Retain a dated row per known member');
      const used=new Set();
      for(const r of rows){
        if(!text(r?.member)||!text(r.time)||!text(r.basis)||!answer(r.a)||!cite(r.refs)||
           !r.refs.every(id=>Array.isArray(s.refs)&&s.refs.includes(id)))
          faults.push('Check member, time, result, reason and exhibits for row '+(rowCount+1));
        if(used.has(r?.member)&&s.a!=='no')faults.push('Resolve a repeated member ID or record a roster defect');
        if(s.a==='yes'&&r?.a==='unknown')faults.push('A roster with an unresolved member is not fully assessed');
        used.add(r?.member);rowCount++;
      }
    }else if(s.rows?.length)faults.push('Only inventory can group member results');
    memberChecks+=rowCount;
    const valid=!faults.length&&(!s.from||visits[s.from-1]?.valid)&&deps.every(n=>visits[n-1]?.valid);
    if(!valid&&!faults.length)faults.push('Check the supporting path first');
    const prior=visits[s.from-1]?.chain??[];
    issues.push(...faults.map(m=>'Step '+i+' · '+m));
    visits.push({i,valid:!!valid,routeOK,edge:edge&&s.from?short(edge.id):'',introduced:s.from&&edge?.metadata.introduced||'',
      chain:[...prior,s.q],loop:prior.includes(s.q),rowCount,faults});
  }
  for(const [idx,item] of (Array.isArray(run?.findings)?run.findings:[]).entries()){
    const f=item??{},faults=[],via=Array.isArray(f.via)?f.via:[];
    if(!text(f.claim)||!answer(f.a)||!cite(f.refs))faults.push('Check claim, result and exhibits');
    if(!unique(f.via)||via.some(n=>!earlier(n,steps.length)||!visits[n-1]?.valid))faults.push('Check cited steps');
    const available=new Set(via.flatMap(n=>steps[n-1]?.refs??[]));
    if(via.length&&cite(f.refs)&&!f.refs.every(id=>available.has(id)))faults.push('Cited steps do not cover the exhibits');
    const good=!faults.length&&via.length>0;
    linked+=Number(good);
    issues.push(...faults.map(m=>'Finding '+(idx+1)+' · '+m));
    findings.push({linked:good,faults});
  }
  for(const b of Array.isArray(run?.stuck)?run.stuck:[]){
    if(!earlier(b?.at,steps.length)||!text(b.wanted)||!text(b.why))issues.push('Describe the obstacle and select the related step.');
  }
  return {issues,steps:steps.length,memberChecks,linked,visits,findings};
}

// No automatic routing. A stopped lead leaves its siblings and the case open.
export function leadOptions(graph,run,n){
  const s=run.steps[n-1];
  if(!s||!Number.isInteger(n))throw Error('Expected a recorded step');
  const id='urn:orcira:core:'+s.q,policy=graph.metadata.reviewPolicy;
  const choices=graph.transitions.filter(t=>t.sourceQuestionId===id&&t.guardOutcome===s.a);
  return {default:s.a==='unknown'?policy.unknown.default:policy.default,
    gap:s.gap,reopen:s.reopen,eligible:choices.map(t=>({q:t.targetQuestionId.split(':').at(-1),
        reason:t.metadata.leadBasis,retain:t.metadata.retainBindings??[],requiresMatch:t.metadata.requiresIndependentMatch})),
    autoSelect:false};
}
