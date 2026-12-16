// Independent accounting for pair adjudication, revised nominations and nested totals.
// No verdicts, underlying linkage reasons or packet identifiers are emitted.
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import assert from 'node:assert/strict';

const [root,data,...history]=process.argv.slice(2);
const read=(base,name)=>JSON.parse(readFileSync(join(base,name+'.json'),'utf8'));
const list=(lane,name)=>readFileSync(join(root,lane,name),'utf8').trim().split(/\r?\n/).filter(Boolean)
  .map(line=>line.split('|').map(t=>t.trim()));
const stored=name=>read(root,name);
const sum=name=>read(data,name);
const sorted=set=>[...set].sort();
const same=(a,b)=>assert.deepEqual(sorted(a),sorted(b));
const active=new Set();
for(const [i,d] of history.entries()){
  if(i!==0)for(const revoked of read(d,'reopen'))assert(active.delete(revoked));
  for(const k of Object.keys(read(d,'provisional')))active.add('0'+(i+4)+'-'+k);
}
assert.equal(active.size,85);
const held=stored('held'),passed=stored('provisional'),names=stored('names'),links=stored('relations');
const all=Object.keys(stored('proposals')),codes=stored('identity-input').prior_codes;
const old=stored('plans-PQ'),changed=new Set(),variant=new Set(),now=new Map();
for(const p of 'PQW')for(let j=1;j<=5;j++){
  for(const [k,...q] of list(p+j,'plans.txt')){
    if(p==='W')continue;
    const values=q[0]==='-'?[]:q;
    if(JSON.stringify(old[p][k])!==JSON.stringify(values)){
      assert.equal(p,'Q');changed.add(k);
    }
    if(p==='Q')now.set(k,values);
  }
}
for(const role of ['G1','G2']){
  const rows=list(role,'delta.txt');
  same(changed,rows.map(x=>x[0]));
  for(const [id,y] of rows)if(y!=='clear')variant.add(id);
}
assert.equal(changed.size,17);
assert.equal(variant.size,9);
same(variant,Object.keys(held).filter(k=>held[k].includes('late_nomination_concern')));
assert.equal([...now.values()].flat().length,586);
const initial=new Set(names.held),common=new Set(names.held),pairs=new Set();
const edge=(a,b)=>b[0]==='R'?[a,b].sort().join('/'):a+'/'+b;
for(const lane of ['I1','I2']){
  const judgments=list(lane,'decisions.txt');
  same(all,judgments.map(x=>x[0]));
  for(const [id,y,refs] of judgments){
    if(y==='clear'){assert.equal(refs,'-');continue}
    if(refs==='-'){common.add(id);initial.add(id)}
    else for(const ref of refs.split(','))pairs.add(edge(id,ref));
  }
}
const tags=Object.keys(links);
const byEdge=new Set(Object.values(links).map(q=>q.join('/')));
assert.equal(byEdge.size,tags.length);
for(const warning of pairs)assert(byEdge.has(warning));
const ratings=['X1','X2'].map(role=>{
  const rows=list(role,'pairs.out');
  same(tags,rows.map(q=>q[0]));
  return new Map(rows.map(q=>q.slice(0,2)));
});
const compulsory=stored('mandatory');
const automatic=new Set(compulsory.map(pair=>pair.join('/')));
same(byEdge,new Set([...pairs,...automatic]));
let cleared=0,agreed=0;
for(const [k,[a,b]] of Object.entries(links)){
  initial.add(a);initial.add(b);
  const yes=ratings.every(panel=>panel.get(k)==='distinct');
  if(yes)agreed++;
  if(yes&&!automatic.has(edge(a,b))&&!(b[0]==='L'&&Number(b.slice(1))<=307))cleared++;
  else{common.add(a);common.add(b)}
}
const shape=stored('shape-check');
const reopened=set=>new Set([...set].map(x=>codes[x]).filter(v=>active.has(v)).concat(shape.reopened));
const stopped=set=>new Set([...set].filter(x=>x[0]==='R').concat(shape.held));
const revoked=reopened(common),after=stopped(common),before=stopped(initial);
same(revoked,stored('reopen'));
same(after,Object.keys(held).filter(k=>held[k].includes('identity')));
const q=sum('summary').boundary,f=sum('extra').flows;
assert.equal(q.cleared??0,cleared);
assert.equal(q.joint_distinct??0,agreed);
assert.equal(f.initial_reopened,reopened(initial).size);
assert.equal(f.initial_provisional,Object.keys(passed).filter(k=>!before.has(k)).length);
assert.equal(f.prior_restored+revoked.size,reopened(initial).size);
assert.equal(f.resolved_more,Object.keys(passed).filter(k=>before.has(k)).length);
assert.equal(Object.keys(passed).length+Object.keys(held).length,100);
for(const id of revoked)assert(active.delete(id));
for(const id of Object.keys(passed))active.add('11-'+id);
assert.equal(sum('carry').reserve.n,active.size);
console.log('Reconciled initial and final screens',tags.length,'links',cleared,'cleared,',active.size,'provisional');
