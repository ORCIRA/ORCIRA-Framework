// Recount raw linkage ballots separately. No identifiers or vote text are emitted.
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import assert from 'node:assert/strict';

const [root,data,...history]=process.argv.slice(2);
const read=(base,name)=>JSON.parse(readFileSync(join(base,name+'.json'),'utf8'));
const list=(lane,name)=>readFileSync(join(root,lane,name),'utf8').trim().split(/\r?\n/).filter(Boolean)
  .map(line=>line.split('|').map(t=>t.trim()));
const saved=name=>read(root,name);
const result=name=>read(data,name);
const same=(a,b)=>assert([...a].sort().join('\n')===[...b].sort().join('\n'),'set mismatch');
const either=(a,b)=>new Set([...a,...b]);
const both=(a,b)=>new Set([...a].filter(x=>b.has(x)));
const except=(a,b)=>new Set([...a].filter(x=>!b.has(x)));
const fields=['org','mechanism','alert'];
const codes=saved('identity-input').prior_codes;
const possible=new Set(Object.keys(saved('proposals')));
const known=new Set(saved('names').held);
const active=new Set();
assert.equal(history.length,7);
const waves=['04','05','06','07','08','09','11'];
for(const [i,d] of history.entries()){
  if(i!==0)for(const revoked of read(d,'reopen'))assert(active.delete(revoked));
  for(const k of Object.keys(read(d,'provisional')))active.add(waves[i]+'-'+k);
}
assert.equal(active.size,92);
const earlier=new Set(active);
const edges=entries=>new Set(entries.map(p=>p.join('/')));
const edge=(a,b)=>b[0]==='R'?[a,b].sort().join('/'):a+'/'+b;
const endpoints=s=>new Set([...s].flatMap(k=>k.split('/')));
const future=c=>new Set([...c].filter(i=>possible.has(i)));
const priors=c=>new Set([...c].map(k=>codes[k]).filter(v=>earlier.has(v)));
function panel(role){
  const records=list(role,'decisions.txt');
  same(records.map(r=>r[0]),possible);
  const fixed=new Set(known),pairs=new Set();
  for(const [k,y,links] of records){
    if(y==='clear'){assert.equal(links,'-');continue}
    if(links==='-')fixed.add(k);
    else for(const ref of links.split(','))pairs.add(edge(k,ref));
  }
  return {fixed,pairs};
}
const summary=result('summary');
function resolve(file,prefix,obligatory,expected,actual){
  const mapping=saved(file),labels=Object.keys(mapping);
  const pairs=edges(Object.values(mapping));
  assert.equal(labels.length,pairs.size);same(pairs,expected);
  let agreed=0,cleared=0,bothMatch=0;
  const blocked=new Set();
  const votes=['1','2'].map(index=>{
    const rows=list(prefix+index,'pairs.out');
    same(labels,rows.map(q=>q[0]));
    return new Map(rows.map(q=>q.slice(0,2)));
  });
  for(const [tag,[i,j]] of Object.entries(mapping)){
    if(votes[0].get(tag)===votes[1].get(tag))bothMatch++;
    const distinct=votes.every(v=>v.get(tag)==='distinct');
    if(distinct)agreed++;
    if(distinct&&!obligatory.has(edge(i,j))&&!(j[0]==='L'&&Number(j.slice(1))<=307))cleared++;
    else {blocked.add(i);blocked.add(j)}
  }
  assert.equal(actual.total,pairs.size);
  assert.equal(actual.cleared??0,cleared);assert.equal(actual.agreement??0,bothMatch);
  assert.equal(actual.joint_distinct??0,agreed);
  assert.equal(actual.retained_warning??0,pairs.size-cleared);
  return blocked;
}
const full=['I1','I2'].map(panel);
const short=['F1','F2'].map(panel);
const mandatory=edges(saved('mandatory'));
// Recover summary-level aliases directly from the public-to-reviewer view.
// Every exact alert, mechanism or organization match is also a full mandatory pair.
const predicted=new Set();
const rows=read(join(root,'F1'),'evidence');
for(const key of mandatory){
  const [a,b]=key.split('/');
  if(!rows[b]||b.startsWith('L')&&Number(b.slice(1))<=187)continue;
  const simplify=s=>s.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim().replace(/(?:^| )(?:(?:inc|incorporated|corporation|corp|llc|ltd|limited|plc|llp)(?: |$))+$/gu,'');
  const parts=i=>rows[i].summary.split(' / ').map(simplify);
  const u=parts(a),v=parts(b);
  if(u.length===fields.length&&v.length===fields.length&&u.some((s,i)=>s===v[i]))predicted.add(key);
}
const large=either(mandatory,either(...full.map(p=>p.pairs)));
const small=either(predicted,either(...short.map(p=>p.pairs)));
const newPairs=except(small,large);
const initial=either(either(...full.map(p=>p.fixed)),resolve('relations','X',mandatory,large,summary.boundary));
const extras=either(either(...short.map(p=>p.fixed)),resolve('other','B',new Set(),newPairs,summary.identity.extra_pairs));
const shape=saved('shape-check');
const reference=either(future(initial),shape.held);
const previous=either(priors(initial),shape.reopened);
const combined=either(reference,future(extras));
const reopened=either(previous,priors(extras));
same(reopened,saved('reopen'));
const rejected=saved('held'),added=new Set(Object.keys(saved('provisional')));
same(combined,Object.keys(rejected).filter(k=>rejected[k].includes('identity')));
const nonOverlap=new Set(Object.keys(rejected).filter(k=>rejected[k].some(t=>t!=='identity')));
const eligible=except(possible,either(reference,nonOverlap));
same(added,except(eligible,combined));
for(const id of reopened)assert(active.delete(id));
for(const id of added)active.add('12-'+id);
assert.equal(result('carry').reserve.n,active.size);
const stats=result('screen');
const z=stats.overall;
for(const [key,expected] of Object.entries({primary_flags:reference.size,combined_flags:combined.size,prior_reopened:previous.size,
    combined_reopened:reopened.size,primary_add:eligible.size,combined_add:added.size,extra_warnings:newPairs.size,early_links:small.size,
    matched_links:both(small,large).size,mandatory_short:predicted.size})) assert.equal(z[key],expected,key);
const [p,q]=short.map(x=>either(x.fixed,future(endpoints(either(x.pairs,predicted)))));
const scope=saved('scope-final'), decisions=saved('mappings');
const low=new Set([...possible].filter(k=>{
  const n=scope[k].issues.length;
  const [a,b]=decisions[k];
  return 2*a.votes.slice(0,n).filter((v,i)=>v&&v===b.votes[i]).length<n;
}));
for(const [mode,guess] of Object.entries({either:either(p,q),both:both(p,q),first:p,second:q})){
  const row=stats.comparison[mode];
  for(const [key,subset] of Object.entries({all:possible,below_half:low,at_least_half:except(possible,low),retained:added,otherwise_eligible:eligible})){
    const expected=key==='all'?row.cells:row.subgroups[key];
    const hit=both(subset,both(guess,reference)).size;
    const false_alarm=both(subset,except(guess,reference)).size;
    const miss=both(subset,except(reference,guess)).size;
    assert.deepEqual({hit,false_alarm,miss,clear:subset.size-hit-false_alarm-miss},expected);
  }
}
console.log('Verified four policies, two link registers and all historical movements.',active.size,'provisional.');
