// Independent recount from text in the assigned folders. Reads only the ordered
// frame and raw views and votes. No Python parsers or compiled reader files.
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';

const dir=process.argv[2];
const read=(...path)=>readFileSync(join(dir,...path),'utf8').trimEnd();
const frame=JSON.parse(read('sample.json')).rows;
const methods=['ordinary','structured'];
const index=new Map(frame.map((p,i)=>[[p.org,p.day,p.interval,'UTC',p.question].join(' '),i]));
assert.equal(index.size,98);
const data=frame.map(()=>({p:{ordinary:[],structured:[]},r:{},x:{}}));
const digest=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const clean=s=>s.slice().sort().join(',');
const minus=(i,s)=>{
  const rank=id=>digest(['10-remove',frame[i].event,id]);
  const first=[...s].sort((a,b)=>rank(a)<rank(b)?-1:1)[0];
  return clean(s.filter(k=>k!==first));
};
const views=['all',...methods,'ordinary_less','structured_less'];
const raw={P:0,R:0,X:0};
for(const block of 'PRX'){
  for(let k=0;k<(block==='P'?8:10);k++){
    const role=block+String(k+1).padStart(block==='P'?1:2,'0');
    const tasks=read(role,'views.txt').split('\n\n');
    const answers=read(role,'votes.txt').split('\n');
    const seen=new Set();
    assert.equal(tasks.length,answers.length);
    tasks.forEach((view,j)=>{
      const [header,prompt,...lines]=view.split('\n');
      const prefix=header.split(' ');
      const i=index.get([...prefix.slice(2),prompt].join(' '));
      assert.ok(i!==undefined&&!seen.has(i),'bad or repeated episode');
      seen.add(i);
      const row=data[i];
      const records=frame[i].records;
      const ids=lines.map(line=>Object.keys(records).find(t=>records[t]===line.slice(3)));
      assert.ok(ids.every(Boolean)&&ids.length===new Set(ids).size,'record not in active file');
      const [tag,y,letters,context]=answers[j].split('|');
      assert.ok(tag===prefix[1]&&['y','n','u'].includes(y),'tag or vote');
      raw[block]++;
      if(block==='P'){
        assert.equal(clean(ids),clean(Object.keys(records)),'file scope');
        const decode=group=>group==='-'?[]:[...group].map(c=>ids[c.charCodeAt(0)-65]);
        const proof=decode(letters),ctx=decode(context);
        assert.ok([...proof,...ctx].every(Boolean)&&!proof.some(id=>ctx.includes(id)));
        row.p[methods[Math.floor(k/4)]].push({y,proof,ctx});
      }else if(block==='R'){
        const type=views[(k+(k<5?i:2*i))%5];
        let expected=clean(Object.keys(records));
        if(type!=='all'){
          const method=type.split('_')[0],{proof}=pick(i,method);
          expected=type.endsWith('_less')?minus(i,proof):clean(proof);
        }
        assert.ok(clean(ids)===expected,'wrong condition');
        (row.r[type]??=[]).push(y);
      }else{
        (row.x[clean(ids)]??=[]).push(y);
      }
    });
  }
}
function pick(i,m){
  const p=data[i].p[m];
  assert.equal(p.length,2);
  return p[(Math.floor(i/2)+(m==='structured'?1:0))%2];
}
const reference=JSON.parse(readFileSync(new URL('./data/results.json',import.meta.url)));
const extended=JSON.parse(readFileSync(new URL('./data/removals.json',import.meta.url)));
const totals={both:0,ordinary_only:0,structured_only:0,neither:0,consensus:0};
const count=()=>({primary:0,same_verdict:0,same_proof:0,lead_sources:0,context:0,proof:0});
const by={ordinary:count(),structured:count()};
const removals={};
for(const m of methods)removals[m]={proofs:0,all_unresolved:0,any_same:0,deletions:0,unresolved:0,same:0};
const match=(votes,target)=>votes.length===2&&votes.every(x=>x===target);
let distinctExtra=0;
for(const [i,row] of data.entries()){
  assert.ok(views.every(k=>row.r[k].length===2));
  const full=row.r.all[0];
  if(match(row.r.all,full))totals.consensus++;
  const wins=[], used=new Set();
  for(const m of methods){
    const other=m==='ordinary'?'structured':'ordinary';
    const t=by[m],a=pick(i,m),b=row.p[m].find(q=>q!==a);
    if(match(row.r.all,a.y)&&match(row.r[m],a.y)){wins.push(m);t.primary++}
    t.same_verdict+=Number(a.y===b.y);
    t.same_proof+=Number(a.y===b.y&&clean(a.proof)===clean(b.proof));
    t.lead_sources+=a.proof.length;t.proof+=a.proof.length+b.proof.length;
    t.context+=a.ctx.length+b.ctx.length;
    let all=true,some=false;
    const eligible=wins.includes(m)&&a.y!=='u'&&a.proof.length>1;
    const d=removals[m];
    for(const key of a.proof){
      const reduced=clean(a.proof.filter(id=>id!==key));
      let votes;
      if(reduced===minus(i,a.proof))votes=row.r[m+'_less'];
      else if(reduced===minus(i,pick(i,other).proof))votes=row.r[other+'_less'];
      else {votes=row.x[reduced];used.add(reduced)}
      assert.equal(votes?.length,2);
      if(eligible){
        d.deletions++;
        if(match(votes,a.y)){some=true;d.same++}
        if(match(votes,'u'))d.unresolved++;else all=false;
      }
    }
    if(eligible){d.proofs++;d.any_same+=Number(some);d.all_unresolved+=Number(all)}
  }
  assert.equal(used.size,Object.keys(row.x).length);
  distinctExtra+=used.size;
  totals[wins.length===2?'both':wins.length===1?wins[0]+'_only':'neither']++;
}
assert.deepEqual(raw,{P:392,R:980,X:220});
assert.equal(distinctExtra,110);
for(const [k,v] of Object.entries(totals))assert.equal(reference.total[k],v);
for(const m of methods){
  for(const [k,v] of Object.entries(by[m]))assert.equal(reference[m].total[k],v);
  for(const [k,v] of Object.entries(removals[m]))assert.equal(extended.counts[m].definite_multi[k],v);
}
console.log('Independent views, decisions and removals verified',raw,totals);
