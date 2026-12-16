// Shared compact-map handoff for the browser and CLI. Keep evidence assessment
// separate from checking whether a reviewer recorded what was checked.
export function handoffReview(graph,run,audit){
  const policy=graph.metadata.reviewPolicy.handoff;
  const required=new Set(policy.required);
  for(const s of run.steps??[]){
    const key=policy.requiredQuestions[s?.q];
    if(key)required.add(key);
  }
  const links=run.handoff??{},issues=[...audit.issues],checks=[];
  if(!audit.findings.length)issues.push('Save a supported finding before handoff.');
  if(audit.linked!==audit.findings.length)issues.push('Link every finding to steps covering its exhibits.');
  if(typeof links!=='object'||Array.isArray(links)||
    Object.keys(links).some(k=>!policy.checks.some(check=>check.id===k)))
    issues.push('Use only the five review categories for this graph.');
  for(const check of policy.checks){
    const ids=links[check.id],mandatory=required.has(check.id);
    let error='';
    if(!Array.isArray(ids))error='Review the findings or mark this check inapplicable.';
    else if(mandatory&&!ids.length)error='Link at least one relevant finding.';
    else if(new Set(ids).size!==ids.length||ids.some(i=>!Number.isInteger(i)||i<1||!audit.findings[i-1]?.linked))
      error='Use unique numbers of linked findings.';
    else if(check.id==='evidence'&&ids.length!==audit.findings.length)
      error='Check every finding against its exhibits.';
    if(error)issues.push(check.title+' · '+error);
    checks.push({...check,mandatory,ids:Array.isArray(ids)?ids:[],error});
  }
  return {ready:!issues.length,issues,checks};
}

// The content digest catches edits after handoff. It does not certify the
// evidence or identify a signer. Canonical key order survives JSON reformatting.
export async function handoffDigest(graphDigest,packet,run){
  const {reviewDigest,...record}=run;
  const canonical=x=>Array.isArray(x)?x.map(canonical):
    x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
  const bytes=new TextEncoder().encode(JSON.stringify(canonical({graphDigest,packet,record})));
  const digest=await crypto.subtle.digest('SHA-256',bytes);
  return Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('');
}
