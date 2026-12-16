// Exhaust every nonempty selection at each individual fork. Exchange checks
// cover all nodes, edges, changed-answer returns and widest branch selections.
import {Worker,isMainThread,workerData,parentPort} from 'node:worker_threads';
import {availableParallelism} from 'node:os';
import {writeFileSync,mkdirSync} from 'node:fs';
import {join} from 'node:path';
import assert from 'node:assert/strict';
import {pin,questions,edges,pathTo,build,exchange,check,short} from './fixtures.mjs';

const answers=['yes','no','unknown'];
const out=new Map([...questions.keys()].map(k=>[k,edges.filter(t=>t.sourceQuestionId===k)]));
const forks=[...out].flatMap(([root,all])=>answers.map(a=>({root,a,choices:all.filter(t=>t.guardOutcome===a)})))
  .filter(x=>x.choices.length>1);
function back(edge){
  const routes=new Map([[edge.targetQuestionId,[]]]);
  for(const [k,path] of routes){
    if(k===edge.sourceQuestionId)return path;
    for(const t of out.get(k))if(!routes.has(t.targetQuestionId))routes.set(t.targetQuestionId,[...path,t]);
  }
}
async function work({index,count,full}){
  const stats={subsets:0,questions:0,edges:0,returns:0,maxima:0,exchange:0};
  async function run(name,args){
    const x=build(name,args);
    assert.deepEqual(check(x),{status:'pass',reasons:[]},name);
    if(full){await exchange(x);stats.exchange++}
  }
  for(const [i,e] of edges.entries()){
    if(i%count!==index)continue;
    const path=[...pathTo(e.sourceQuestionId),e],name=short(e.id);
    await run('edge-'+name,{path,end:'yes'});stats.edges++;
    const loop=back(e);
    if(loop)for(const end of answers)if(end!==e.guardOutcome){
      await run('back-'+end+'-'+name,{path:[...path,...loop],end});stats.returns++;
    }
  }
  let n=0;
  for(const k of questions.keys()){
    if(n++%count!==index)continue;
    await run('node-'+short(k),{root:k,path:pathTo(k),end:'yes'});stats.questions++;
  }
  for(const {root,a,choices} of forks){
    const path=pathTo(root),limit=2**choices.length;
    assert(choices.length<25);
    for(let mask=index+1;mask<limit;mask+=count){
      const fork=choices.filter((_,i)=>mask&(2**i));
      const id='subset-'+short(root)+'-'+a+'-'+mask;
      const x=build(id,{root,path,fork});
      assert.deepEqual(check(x),{status:'pass',reasons:[]},id);
      stats.subsets++;
      if(mask===limit-1){
        stats.maxima++;
        if(full){await exchange(x);stats.exchange++}
      }
    }
  }
  return stats;
}
if(isMainThread){
  const folder=process.argv[2],full=process.argv.includes('--exchange');
  const count=Math.min(8,availableParallelism());
  const result=await Promise.all(Array.from({length:count},(_,index)=>new Promise((resolve,reject)=>{
    const worker=new Worker(new URL(import.meta.url),{workerData:{count,index,full}});
    worker.once('error',reject);
    worker.once('message',resolve);
    worker.once('exit',code=>{if(code)reject(new Error('Worker exited '+code))});
  })));
  const sums=Object.fromEntries(Object.keys(result[0]).map(k=>[k,result.reduce((n,r)=>n+r[k],0)]));
  assert.equal(sums.subsets,forks.reduce((n,f)=>n+2**f.choices.length-1,0));
  assert.equal(sums.maxima,forks.length);
  assert.equal(sums.questions,questions.size);
  assert.equal(sums.edges,edges.length);
  assert.equal(sums.returns,2*edges.filter(back).length);
  assert.equal(sums.exchange,full?sums.edges+sums.maxima+sums.returns+sums.questions:0);
  mkdirSync(folder,{recursive:true});
  writeFileSync(join(folder,'sweep.json'),JSON.stringify({pin,...sums},null,2)+'\n');
  console.log(sums);
}else parentPort.postMessage(await work(workerData));
