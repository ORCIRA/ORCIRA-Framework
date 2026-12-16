import {directOrder,focus} from '../focus.mjs';
import {build,pre,pathTo,graph,questions,short} from '../fixtures.mjs';
import {navigation} from '../eligibility.mjs';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import assert from 'node:assert/strict';
const [source,out]=process.argv.slice(2);
const bytes=readFileSync(source);
assert.equal(createHash('sha256').update(bytes).digest('hex'),'7a951dd6b03953c2bd482da3a48c6e81430042a6af585fcc5124b7f8aff638f9');
const study=JSON.parse(bytes);
const old=JSON.parse(readFileSync(new URL('../../v11/shared/core.definition.json',import.meta.url)));
assert.equal(graph.metadata.derivedFrom.sha256,study.pin);
assert.deepEqual(graph.entryQuestionIds,old.entryQuestionIds);
assert.deepEqual(graph.transitions,old.transitions);
assert.deepEqual(graph.questions.map(q=>{
  const x=structuredClone(q);
  x.metadata.layerVersion=old.version;
  delete x.metadata.findingPolicy;
  return x;
}),old.questions);
const choices=[];
for(const c of study.cases)for(const arm of ['open','guided']){
  for(const s of c[arm].steps.filter(x=>x.route==='linked')){
    const prev=c[arm].steps[s.parent-1];
    assert(prev.id<s.id);
    const context={alert:c.alert,claim:prev.claim,basis:prev.basis,reopen:prev.reopen};
    const order=directOrder('urn:orcira:core:'+prev.q,({y:'yes',n:'no',u:'unknown'})[prev.a],context);
    const rank=arr=>arr.findIndex(x=>short(x.target)===s.q)+1;
    const i=rank(order.before),j=rank(order.after);
    assert(i&&j);
    const score=order.after[j-1].score;
    choices.push({case:c.id,arm,visit:s.id,parent:prev.id,from:prev.q,guard:prev.a,to:s.q,
      n:order.before.length,before:i,after:j,tied:order.after.filter(x=>score===x.score).length>1});
  }
}
function stats(rows){
  const metric=k=>({first:rows.filter(x=>x[k]===1).length,three:rows.filter(x=>x[k]<=3).length,
    five:rows.filter(x=>x[k]<=5).length,mrr:rows.length?rows.reduce((sum,x)=>sum+1/x[k],0)/rows.length:null});
  return {n:rows.length,before:metric('before'),after:metric('after'),higher:rows.filter(x=>x.before>x.after).length,
    lower:rows.filter(x=>x.before<x.after).length,ties:rows.filter(x=>x.tied).length};
}
const results={};
for(const arm of ['open','guided','both']){
  const rows=choices.filter(x=>arm==='both'||x.arm===arm);
  results[arm]={all:stats(rows),larger:stats(rows.filter(x=>x.n>3)),
    byCase:Object.fromEntries(study.cases.map(c=>[c.id,stats(rows.filter(x=>x.case===c.id))]))};
}
const menuRows=[];
const starts=new Map(graph.entryQuestionIds.filter(q=>!pre(q).length).map(q=>[q,[]]));
for(const [q,path] of starts)for(const e of graph.transitions)
  if(e.sourceQuestionId===q&&!starts.has(e.targetQuestionId))starts.set(e.targetQuestionId,[...path,e]);
for(const [q,node] of questions)for(const end of ['yes','no','unknown']){
  const t=build('menu-'+short(q),{root:q,path:starts.get(q)??pathTo(q),end});
  const last=t.record.entries.filter(v=>v.type==='Assessment').at(-1);
  const raw=navigation(t.record.entries,last.id);
  const context={claim:node.prompt};
  const fixed=focus(raw,context),ordered=focus(raw,context,true);
  assert.deepEqual(fixed.first.concat(fixed.other),raw.groups);
  assert.deepEqual(ordered,focus(raw,context,true));
  assert.deepEqual(ordered.first.concat(ordered.other).map(v=>JSON.stringify(v)).sort(),
    raw.groups.map(v=>JSON.stringify(v)).sort());
  assert(!ordered.autoSelect&&!fixed.autoSelect);
  menuRows.push({id:short(q),end,groups:raw.groups.length,first:fixed.first.length,more:fixed.other.length,
      options:raw.groups.flatMap(x=>x.options).length,initialOptions:fixed.first.flatMap(x=>x.options).length});
}
const sum=k=>menuRows.reduce((n,r)=>n+r[k],0);
results.menus={n:menuRows.length,groups:sum('groups'),first:sum('first'),other:sum('more'),options:sum('options'),
  initialOptions:sum('initialOptions'),largest:Math.max(...menuRows.map(x=>x.initialOptions)),
  over3:menuRows.filter(x=>x.groups>3).length};
for(const [name,rows] of Object.entries({choices,menus:menuRows})){
  const table=[Object.keys(rows[0]),...rows.map(x=>Object.values(x))];
  writeFileSync(join(out,name+'.csv'),table.map(r=>r.join(',')).join('\n')+'\n');
}
writeFileSync(join(out,'choices.json'),JSON.stringify(results,null,2)+'\n');
console.log(results.both.all,results.both.larger,results.menus);
