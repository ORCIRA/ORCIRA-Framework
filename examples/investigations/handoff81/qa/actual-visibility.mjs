import {spawn} from 'node:child_process';
import {pathToFileURL} from 'node:url';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const base=process.env.BASE,qa=process.cwd();
const metadata=JSON.parse(fs.readFileSync(base+'/human/facilitator.json')).J1;
const bin='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const child=spawn(bin,['--headless','--disable-background-networking','--disable-component-update','--disable-sync','--no-first-run','--no-default-browser-check','--disable-extensions','--disable-default-apps','--host-resolver-rules=MAP * ~NOTFOUND','--user-data-dir='+fs.mkdtempSync(qa+'/tab-profile-'),'--remote-debugging-pipe','about:blank'],{stdio:['ignore','ignore','ignore','pipe','pipe']});
let seq=0,queue={},buf='';const delay=ms=>new Promise(r=>setTimeout(r,ms));
let download;
child.stdio[4].setEncoding('utf8').on('data',chunk=>{
 buf+=chunk;
 for(let i;(i=buf.indexOf('\0'))>=0;){
  const raw=buf.slice(0,i);buf=buf.slice(i+1);const data=JSON.parse(raw);
  if(data.method==='Browser.downloadProgress'&&data.params.state==='completed')download=data.params;
  if(!data.id)continue;
  const [resolve,reject]=queue[data.id];delete queue[data.id];
  if(data.error)reject(data.error);else resolve(data.result);
 }
});
const send=(method,params={},sessionId)=>new Promise((resolve,reject)=>{
 const id=++seq;queue[id]=[resolve,reject];child.stdio[3].write(JSON.stringify({id,method,params,sessionId})+'\0')
});
const stop=setTimeout(()=>{child.kill();process.exit(1)},18000);
try{
 const {targetInfos}=await send('Target.getTargets');
 const {targetId}=targetInfos.find(t=>t.type==='page')||await send('Target.createTarget',{url:'about:blank'});
 const {sessionId:s}=await send('Target.attachToTarget',{targetId,flatten:true});
 const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,userGesture:true},s);assert(!r.exceptionDetails,JSON.stringify(r));return r.result.value};
 await send('Network.enable',{},s);
 await send('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:0,uploadThroughput:0},s);
 await send('Browser.setDownloadBehavior',{behavior:'allowAndName',downloadPath:qa,eventsEnabled:true});
 await send('Page.navigate',{url:pathToFileURL(base+'/human/'+metadata.files[1]).href},s);
 for(let i=0;i<40&&!await run('!!document.getElementById("start")');i++)await delay(100);
 const start=await run(`window.events=[];document.addEventListener('visibilitychange',()=>events.push([document.visibilityState,performance.now()]));document.getElementById('start').click();performance.now()`);
 await delay(300);
 const {targetId:second}=await send('Target.createTarget',{url:'about:blank',newWindow:false,background:false});
 await send('Target.activateTarget',{targetId:second});await delay(1250);
 await send('Target.activateTarget',{targetId});await delay(350);
 const events=await run('window.events');console.log('Tab switching',events);
 assert.deepEqual(events.map(e=>e[0]),['hidden','visible']);
 const end=await run(`for (let i=1;i<=3;i++){document.querySelector('[name=a'+i+'][value=unstated]').click()} document.getElementById('unresolved').value='0';document.getElementById('ease').value='2';document.getElementById('notes').value='QA simulation only, real visibility timer check.';document.getElementById('attest').click();document.getElementById('lock').click();document.getElementById('download').click();performance.now()`);
 for(let i=0;i<40&&!download;i++)await delay(100);
 const output=qa+'/'+download.guid;
 const payload=JSON.parse(fs.readFileSync(output));fs.renameSync(output,qa+'/visibility-partial.json');
 const active=payload.results[0].reconstruction.activeSeconds;
 const hidden=events[1][1]-events[0][1];
 console.log({wallMs:end-start,hiddenMs:hidden,expectedSeconds:(end-start-hidden)/1000,exportedSeconds:active});
 assert(Math.abs(active-(end-start-hidden)/1000)<0.16);
}finally{clearTimeout(stop);await send('Browser.close').catch(()=>child.kill())}
