// Synthetic histories to distinguish a stopped lead from a reviewed handoff.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,mkdtempSync,rmSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {tmpdir} from 'node:os';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const root=resolve(import.meta.dirname,'../../..'), tmp=mkdtempSync(join(tmpdir(),'orcira-handoff-'));
const load=file=>import(pathToFileURL(join(root,file)));
const {validateBundle}=await load('core/v0.1.0-draft.1/index.mjs');
const {checkComposition}=await load('examples/investigations/v2/composition.mjs');
const {checkRoutes,checkInvestigation}=await load('examples/investigations/v5/routing.mjs');
const {reviewRecord}=await load('examples/investigations/v4/replay.mjs');
const src=join(root,'examples/investigations/v5/shared/core.definition.json');
const content=readFileSync(src,'utf8'), graph=JSON.parse(content);
const qs=Object.fromEntries(graph.questions.map(q=>[q.metadata.displayId,q]));
const trace=(id,items,expected)=>({id,expected,scope:'2026-12-01, 01:00–02:00 UTC',
  title:'Structural test only',trigger:'Synthetic graph traversal.',conclusion:'Structure only.',
  steps:items.map(([q,answer,from],i)=>({q,answer,from,
    evidence:'Synthetic structural test '+(i+1)+' for '+q+' with outcome '+answer+'.',
    bindings:Object.fromEntries(Object.keys(qs[q].parameters).filter(k=>k!=='window').map(k=>[k,'test-'+k])),
    inputs:q==='handoff'?Array.from({length:i},(_,n)=>n+1):from?[from]:[]}))});
const first=[['Q1','no',0],['Q589','unknown',1]], second=[['Q15','no',0],['Q558','no',1]];
const examples=[
 trace('probe-A',first,'review'),
 trace('probe-B',[...first,['handoff','yes',1]],'pass'),
 trace('probe-C',[...first,['handoff','unknown',1]],'review'),
 trace('probe-D',second,'review'),
 trace('probe-E',[...second,['handoff','yes',0]],'pass'),
 trace('probe-F',[['Q1','yes',0],['Q3','yes',1],['Q1','yes',2],['handoff','yes',3]],'pass'),
 trace('probe-G',[['Q5','yes',0],...Array.from({length:20},(_,i)=>['relation','unknown',i+1]),['handoff','yes',21]],'pass'),
 trace('probe-H',[...second,['handoff','unknown',0]],'review'),
 trace('probe-I',[...first,['handoff','yes',0]],'pass')
];
const results=[];
try{
 const path=join(tmp,'examples.json');
 writeFileSync(path,JSON.stringify(examples));
 execFileSync(process.execPath,[join(root,'review/core-investigations/exchange.mjs'),root,tmp,src,path,'--traces']);
 for(const {id,expected,steps} of examples){
   const record=JSON.parse(readFileSync(join(tmp,id+'.record.json'),'utf8'));
   const bundle={format:'tensor-investigation-bundle',bindingVersion:graph.contractRef.bindingVersion,record,definitions:[{path:'core.definition.json',content}]};
   checkComposition(bundle);
   const historical=await validateBundle(bundle);
   const current=await validateBundle({...bundle,record:{...record,view:{mode:'current',selectionDecisionIds:[record.entries.at(-1).id]}}});
   const route=checkRoutes(graph,record), review=reviewRecord(record);
   assert.deepEqual([historical.status,current.status,route.status,review.status],['pass','pass','pass',expected]);
   assert.equal(checkInvestigation(graph,record).status,expected);
   if(id==='probe-I'){
     assert.equal(review.open.length,1);
     const early=structuredClone(record);
     const inv=early.entries.find(e=>e.questionId===qs.handoff.id);
     const idx=early.entries.findIndex(e=>e.type==='Assessment');
     early.entries.splice(early.entries.indexOf(inv),1);
     early.entries.splice(idx,0,inv);
     assert(checkRoutes(graph,early).reasons.some(x=>x.endsWith('requires assessed leads')));
     const fake=structuredClone(record);
     fake.entries.find(e=>e.questionId===qs.handoff.id).metadata.resume={'case-inventory':['made-up']};
     assert.equal(checkRoutes(graph,fake).status,'review');
     const late=structuredClone(record);
     late.entries.push({...record.entries.find(e=>e.type==='QuestionInstance'),id:'urn:late'});
     assert(checkInvestigation(graph,late).reasons.includes('later-work urn:late'));
   }
   results.push({id,history:steps.map(({q,answer,from})=>({q,answer,from})),historical:historical.status,
     current:current.status,routing:route.status,handoff:review.status,open:review.open.length,reasons:review.reasons});
 }
 console.log(JSON.stringify(results,null,2));
}finally{rmSync(tmp,{recursive:true,force:true})}
