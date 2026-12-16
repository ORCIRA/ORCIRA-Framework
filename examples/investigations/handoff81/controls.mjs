// Challenge copies only. Each panel has six cases and never sees two versions of a record.
import {mkdirSync, readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {auditCase} from '../v8/analyst.mjs';
import {handoffReview,handoffDigest} from '../v8r1/handoff.mjs';
import assert from 'node:assert/strict';
const load=p=>JSON.parse(readFileSync(p)), out=process.argv[2], data=process.argv[3];
const file=p=>new URL(p,import.meta.url);
const print=(p,x)=>writeFileSync(p,JSON.stringify(x,null,2)+'\n');
const sha=x=>createHash('sha256').update(x).digest('hex');
const raw=readFileSync(file('../v8r1/shared/core.definition.json'));
const graph=JSON.parse(raw),pin=sha(raw),packets=load(file('inputs/evidence.json'));
const checks=[],evaluation=[];
mkdirSync(out,{recursive:true});
for(const panel of [1,2]){
  const batch=[];
  for(const [i,[author,n]] of [['J1',6],['A2',7],['S1',6],['J2',8],['S1',6],['A2',8]].entries()){
    const packet=packets[i],id=packet.id,rec=load(join(data,'records',author+'-'+id+'.json'));
    const token=sha('proof-401/'+panel+'/'+id).slice(0,10),target=rec.findings[n-1];
    const changed=(panel===1)===[0,2,4].includes(i);
    assert.equal(await handoffDigest(pin,packet,rec),rec.reviewDigest);
    const before=target.a;
    if(changed)target.a=before==='yes'?'no':'yes';
    const fresh=await handoffDigest(pin,packet,rec);
    const digestMismatch=fresh!==rec.reviewDigest;
    assert.equal(digestMismatch,changed);
    rec.reviewDigest=fresh;
    const ready=handoffReview(graph,rec,auditCase(graph,packet,rec)).ready;
    assert(ready);
    checks.push({panel,token,id,author,n,changed,before,after:target.a,digestMismatch,ready});
    const {version,reviewDigest,...record}=rec;
    batch.push({token,target:'F'+n,record,exhibits:packet.exhibits});
  }
  print(join(out,'control'+panel+'.json'),batch.sort((a,b)=>a.token.localeCompare(b.token)));
  if(process.argv.includes('--score')){
    for(const code of panel===1?'AC':'BD'){
      const results=load(file('results/controls/ctl'+code+'.json'));
      assert.deepEqual(results.map(x=>x.token).sort(),batch.map(x=>x.token));
      for(const r of results){
        const test=checks.find(c=>c.token===r.token);
        assert.equal(typeof r.supported,'boolean');
        const exhibits=batch.find(x=>x.token===r.token).exhibits;
        assert(r.refs.length && r.refs.every(e=>exhibits.some(x=>x.id===e)));
        evaluation.push({...test,reader:code,...r,correct:r.supported!==test.changed});
      }
    }
  }
}
print(join(out,'challenges.json'),checks);
if(evaluation.length){
  print(join(data,'control-results.json'),evaluation);
  for(const changed of [true,false]){
    const xs=evaluation.filter(r=>r.changed===changed);
    console.log(changed?'Reversed':'Original',xs.filter(r=>r.correct).length,'correct out of',xs.length);
  }
}
