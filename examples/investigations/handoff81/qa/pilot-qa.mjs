import {chromium} from '/opt/homebrew/lib/node_modules/playwright/index.mjs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const base=process.env.BASE,qa=process.cwd();
const metadata=JSON.parse(fs.readFileSync(base+'/human/facilitator.json')).J1;
const [author,reader]=metadata.files.map(n=>base+'/human/'+n);
const tasks=JSON.parse(fs.readFileSync(reader,'utf-8').match(/id="bundle">(.*?)<\/script>/)[1]).tasks;
const recordPath=base+'/records/J1-D01.json', authorRecord=JSON.parse(fs.readFileSync(recordPath));
const browser=await chromium.launch({channel:'chrome',headless:true,downloadsPath:qa,args:['--disable-background-networking','--disable-component-update','--disable-sync']});
console.log('Chrome', browser.version(), 'J1',reader);
async function test(width,desk){
 const started=performance.now(),label=desk?'author':'reader';
 const context=await browser.newContext({offline:true,acceptDownloads:true,viewport:{width,height:width<=390?844:900},reducedMotion:'reduce'});
 const p=await context.newPage(), errors=[];
 p.setDefaultTimeout(4000);
 p.on('pageerror',err=>errors.push(err.message));
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 p.on('request',r=>{if(!/^(file:|blob:)/.test(r.url()))errors.push(r.url())});
 const $=s=>p.locator(s), check=s=>$(s).check(), click=s=>$(s).click(), text=s=>$(s).innerText(), select=(s,v)=>$(s).selectOption(String(v)), fill=(s,v)=>$(s).fill(v);
 const screenshot=tag=>p.screenshot({path:qa+'/'+label+'-'+width+'-'+tag+'.png'});
 const save=async (button,filename,keep)=>{
  const result=p.waitForEvent('download');
  await click(button); const d=await result;
  assert.equal(d.suggestedFilename(),filename);
  if(keep)await d.saveAs(qa+'/'+keep);
  return JSON.parse(fs.readFileSync(await d.path()));
 };
 let checks=0,maxOverflow=-Infinity,phase='initial',timings=[];
 const fit=async name=>{
  phase=name;
  const overflow=await p.evaluate(()=>[document.documentElement.scrollWidth-window.innerWidth,...[...document.querySelectorAll('article, #jump, .entry, fieldset, #checks, #exhibits, #review')].filter(n=>n.getClientRects().length>0).map(n=>n.scrollWidth-n.clientWidth)]);
  const worst=Math.max(...overflow);
  maxOverflow=Math.max(maxOverflow,worst);
  assert(worst<=0,width+' '+name+' overflow by '+worst);
  assert.deepEqual(errors,[]);
  checks++;
 };
 try{
  await p.goto(pathToFileURL(desk?author:reader).href);
  await fit('open');await screenshot('welcome');
  if(desk){
   assert.equal(await $('#case option').count(),1);
   assert.equal(await $('#case').inputValue(),authorRecord.id);
   await click('#finish'); assert(await $('#finalize').isDisabled());
   const file=p.waitForEvent('filechooser');
   await click('#import');await (await file).setFiles(recordPath);
   await p.getByText(/Imported reviewed|Import failed/).waitFor();
   assert.match(await text('#message'),/Imported reviewed/);
   assert.equal(await text('#counts'),authorRecord.steps.length+' steps · '+authorRecord.findings.length+' findings');
   await fit('imported');
   await $('#visit-1 .ref').first().click();
   assert.equal(await $('#exhibits :target').count(),1);
   await fit('citation');
   await click('#finish');assert(await $('#finalize').isEnabled());
   assert.equal(await text('#progress'),'5 of 5');
   assert.equal(await $('#checks details').count(),5);
   for(const [id,arr] of Object.entries(authorRecord.handoff)){
    const selector='#checks [data-kind='+id+']';
    const links=await $(selector+' input:checked').evaluateAll(nodes=>nodes.map(n=>Number(n.value)));
    assert.deepEqual(links,arr);
    await click(selector+' summary');await fit('expanded '+id); await click(selector+' summary');
   }
   await screenshot('review');
   const saved=await save('#finalize','ORCIRA-D01-handoff.json',width===1280?'author-checked.json':null);
   assert.deepEqual(saved,authorRecord);
   await click('#checks [data-kind=evidence] summary');
   await click('#checks [data-kind=evidence] input:checked >> nth=0');
   assert(await $('#finalize').isDisabled());
   await click('#checks [data-kind=evidence] .multi');
   assert(await $('#finalize').isEnabled());
   await fit('check changes');
   console.log(width,label,'import+roundtrip',authorRecord.steps.length,authorRecord.findings.length);
  }else{
   assert(await $('#download').isHidden());assert(await $('#goExhibits').isHidden());
   const temp='ORCIRA-review-'+metadata.label+'-partial.json';
   const final='ORCIRA-review-'+metadata.label+'.json';
   let prior=[];
   for(const [i,task] of tasks.entries()){
    const {caseId,token,exhibits,questions,record}=task;
    const now=()=>p.evaluate(()=>performance.now());
    const before=await now();
    await click(i===0?'#start':'#next');
    assert.match(await text('#subtitle'),new RegExp(caseId));
    assert.equal(await $('#answerForm .claim').count(),questions.length);
    assert.equal(await $('#answerForm input:checked').count(),0);
    const hidden=async()=>{
     assert(await $('#goExhibits').isHidden());
     assert.equal(await $('[data-open], [data-jump^=E], #source [id^=ex]').count(),0);
     const body=await text('body');assert(exhibits.every(e=>!body.includes(e.text)));
    };
    await hidden();
    await fit(caseId+' reconstruction');
    if(i===0)await screenshot('reconstruct');
    await click('#lock');await hidden();
    const step='S'+record.findings[0].via[0];
    await click('#F1 [data-jump='+step+']');await hidden();
    assert.equal(await p.evaluate(()=>document.activeElement.id),step);
    await fit(caseId+' steps');
    await click('#'+step+' [data-jump=F1]');await hidden();
    assert.equal(await p.evaluate(()=>document.activeElement.id),'F1');
    await click('#goAnswers');
    const answers=[{a:'yes',loc:'F1'},{a:'unknown',loc:'S1'},{a:'unstated',loc:'-'}];
    for(const [j,ans] of answers.entries()){
     const n=j+1;
     await check('[name=a'+n+'][value='+ans.a+']');
     if(ans.loc!=='-')await select('#loc'+n,ans.loc);
     else {assert(await $('#loc'+n).isDisabled());assert.equal(await $('#loc'+n).inputValue(),'-')}
    }
    const unresolved=record.steps.findIndex(s=>s.reopen)+1;
    const reopen='QA simulation only. '+record.steps[unresolved-1].reopen;
    assert(await $('#reopen').isHidden());
    await select('#unresolved',unresolved);
    assert(await $('#reopen').isVisible());
    await fill('#reopen',reopen);await select('#ease',3);await select('#confidence',2);
    await fill('#notes','QA simulation only. Automated browser test, no human responses.');
    await click('#lock');await hidden();assert(await $('#attest').evaluate(n=>n.validity.valueMissing));
    await check('#attest');await select('#loc1','-');await click('#lock');
    assert.match(await text('#notice'),/finding or step/);await hidden();
    await select('#loc1','F1');await fill('#reopen','   ');await click('#lock');
    assert.match(await text('#notice'),/evidence/);await hidden();
    await fill('#reopen',reopen);
    const pauseStart=await now();
    await click('#pause');assert(await $('#session').isHidden());assert(await $('#exporter').isHidden());
    await fit('paused');
    await p.waitForTimeout(i===0?900:300);await click('#resume');
    const pauseEnd=await now();
    assert.equal(await $('#reopen').inputValue(),reopen);
    await click('#lock');const mid=await now();
    assert(await $('#lock').isHidden());assert(await $('#goExhibits').isVisible());
    assert.equal(await $('#answerForm .claim .inset').count(),answers.length);
    assert.equal(await $('#answerForm input:checked').count(),0);
    await fit(caseId+' verification');if(i===0)await screenshot('verify');
    const locked=await save('#download',temp);
    assert.equal(locked.complete,false);
    assert.deepEqual(locked.results.slice(0,-1),prior);
    const last=locked.results.at(-1);
    assert.equal(last.verification,undefined);assert.equal(last.caseId,caseId);assert.equal(last.token,token);
    const recon=last.reconstruction;
    assert.deepEqual(recon.answers,answers);
    assert.equal(recon.unresolvedStep,unresolved);
    assert.equal(recon.reopen,reopen);assert.equal(recon.ease,3);assert.equal(recon.confidence,2);
    assert.equal(recon.exhibitOpens,0);assert.equal(recon.stepJumps,1);assert.equal(recon.findingJumps,1);
    assert(Math.abs((mid-before-(pauseEnd-pauseStart))/1000-recon.activeSeconds)<0.28,JSON.stringify({before,mid,pauseStart,pauseEnd,recon}));
    assert.equal(await $('#source details[open]').count(),0);
    await click('[data-open=E1]');
    assert.equal(await $('#ex0 p').textContent(),exhibits[0].text);
    await click('[data-open=E1]');assert(await $('#ex0 p').isHidden());
    await click('[data-open=E1]');assert(await $('#ex0 p').isVisible());
    await click('#goFindings');await click('#F1 [data-jump=E1]');
    assert(await $('#ex0 p').isVisible());
    assert.equal(await $('#ex0 p').textContent(),exhibits[0].text);
    await fit(caseId+' reopened');
    await click('#goAnswers');
    const verified=[{a:'yes',action:'agree',refs:['E1','E2']},{a:'no',action:'correct',refs:['E2']},{a:'unknown',action:'add',refs:['E3']}];
    for(const [j,ans] of verified.entries()){
     const n=j+1;
     await check('[name=a'+n+'][value='+ans.a+']');
     await select('#action'+n,ans.action);
     if(j!==0)for(const v of ans.refs)await check('[name=r'+n+'][value='+v+']');
    }
    await select('#ease',2);await fill('#notes','QA simulation only. Automated browser test, no human responses.');
    await click('#verify');assert.match(await text('#notice'),/at least one exhibit/);
    for(const v of verified[0].refs)await check('[name=r1][value='+v+']');
    await click('#verify');const after=await now();
    assert(await $('#session').isHidden());await fit(caseId+' done');
    const done=i===tasks.length-1;
    const downloaded=await save('#download',done?final:temp,done?(width===1280?'qa.json':'qa-'+width+'.json'):null);
    assert.equal(downloaded.label,metadata.label);
    assert.equal(downloaded.complete,done);assert.equal(downloaded.results.length,i+1);
    assert.deepEqual(downloaded.results.slice(0,-1),prior);
    const returned=downloaded.results.at(-1);assert.deepEqual(returned.reconstruction,recon);
    const ver=returned.verification;
    assert.deepEqual(ver.answers,verified);assert.equal(ver.confidence,null);
    assert.equal(ver.exhibitOpens,3);assert.equal(ver.findingJumps,0);assert.equal(ver.stepJumps,0);
    assert(Math.abs((after-mid)/1000-ver.activeSeconds)<.28);
    prior=downloaded.results;
    timings.push([caseId,recon.activeSeconds,ver.activeSeconds]);
   }
   assert(await $('#next').isHidden());assert.equal(await text('#endHead'),'Review complete');
   await screenshot('complete');
  }
  console.log('PASS',label,width,checks,'overflow',maxOverflow,Math.round(performance.now()-started)+'ms',timings);
 }catch(e){
  console.log('FAIL',label,width,phase,errors,await $('#message,#notice').allTextContents(),e.message);
  await screenshot('error');throw e;
 }finally{await context.close()}
}
try{
 const args=process.argv.slice(2);
 const widths=args.length?args.map(Number):[1280,390,320,768];
 for(const width of widths){
  for(const desk of (width===1280&&process.env.SKIPDESKTOP?[true]:[false,true])){
   try{await test(width,desk)}catch(e){console.error(e.stack);process.exitCode=1}
  }
 }
}finally{await browser.close()}
