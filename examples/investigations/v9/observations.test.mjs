import assert from 'node:assert/strict';
import test from 'node:test';
import {checkObservation} from './observations.mjs';
import {exampleFacts} from './observation-examples.mjs';

const scopes={
  payload:'transferId',
  order:'leftId rightId',
  threshold:'personId objectId revisionId activityId unitKind thresholdId',
  'actor-test':'personId operationId systemId roleId',
  display:'revisionId itemId systemId viewId',
  'part-trace':'messageId mailboxId revisionId partId attachmentId fileVersion systemId',
  'artifact-risk':'artifactVersion criterionId alternativeId analysisScope'
};
const start='2026-02-01T09:00:00Z',end='2026-02-01T09:30:00Z',outside='2026-02-01T09:30:00.001Z';
const window={status:'bounded',start,end};
function fixture(key,answer='yes',count=1){
  const bindings=Object.fromEntries(('subject '+scopes[key]).split(' ').map(k=>[k,'urn:test:'+k]));
  if(key==='threshold')bindings.thresholdId='urn:orcira:count:5';
  const refs=Array.from({length:count},(_,i)=>({metadata:{
    exhibitId:'E'+i,recordId:'r'+i,materialId:'m'+i,sourceFamily:'s'+i
  }}));
  return {key,answer,bindings,window,refs,facts:exampleFacts(key,answer,bindings,window,refs)};
}
function check(t,expected,changes={}){
  const {key,answer,bindings,window,facts,refs}={...t,...changes};
  assert.equal(checkObservation(key,answer,bindings,window,facts,refs),expected,key+' '+answer);
}
const change=(t,fields,expected=false)=>check(t,expected,{facts:{...t.facts,...fields}});

test('all seven tests require direct citations and exact answers, scopes and fact shapes',()=>{
  for(const key of Object.keys(scopes))for(const answer of ['yes','no','unknown']){
    const t=fixture(key,answer,2);
    check(t,true);
    for(const facts of [null,[],{},false,{...t.facts,extra:true}])check(t,false,{facts});
    for(const refs of [null,[],[null],[{}],[t.refs[0],t.refs[0]]])check(t,false,{refs});
    for(const other of ['yes','no','unknown','invalid'])if(answer!==other)check(t,false,{answer:other});
    check(t,false,{bindings:{...t.bindings,subject:' '}});
    check(t,false,{window:{...window,start:outside}});
    if(answer==='unknown')continue;
    check(t,false,{refs:t.refs.slice(1)});
    for(const field of scopes[key].split(' '))check(t,false,{bindings:{...t.bindings,[field]:'urn:test:another'}});
  }
  check(fixture('order','unknown'),false,{key:'unrecognized'});
});

test('zero payload needs a final receiving count for the exact attempt',()=>{
  const t=fixture('payload','no');
  for(const edit of [{final:false},{side:'sender'},{payloadBytes:-1},{payloadBytes:1},{transferId:'other'}])change(t,edit);
  change(fixture('payload'),{payloadBytes:1,final:false},true);
});

test('strict precedence accounts for clock uncertainty, offsets, reverse order and ties',()=>{
  const t=fixture('order'),{left,right}=t.facts;
  change(t,{left:{...left,max:'2026-02-01T10:29:59.999+01:00'}},true);
  change(t,{left:{...left,max:end}});
  change(t,{right:{...right,min:outside,max:outside}});
  change(t,{left:{...left,min:end}});
  change(t,{left:{...left,max:'2026-02-01T09:01:00'}});
  change(t,{left:{...left,max:'2026-02-30T09:01:00Z'}});
  change(t,{left:{...left,exhibitIds:[]}});
  change(t,{left:{...left,caused:right.eventId}});
  const no=fixture('order','no');
  change(no,{right:{...right,min:start,max:end}},true);
  change(no,{right},true);
  change(no,{left:{...left,max:end},right});
});

test('only distinct, dated personal actions count, and a shortfall needs complete coverage',()=>{
  const t=fixture('threshold'),{coverage,items}=t.facts;
  change(t,{items:[...items,items[0]]},true);
  change(t,{items:[...items.slice(1),items[1]]});
  for(const fields of [{kind:'display'},{personId:'other'},{revisionId:'other'},{itemId:' '},
    {observedAt:outside},{exhibitIds:['elsewhere']},{exhibitIds:['E0','E0']},{extra:true}]){
    change(t,{items:[{...items[0],...fields},...items.slice(1)]});
  }
  for(const value of ['0','-1','5.0','05','9007199254740992']){
    check(t,false,{bindings:{...t.bindings,thresholdId:'urn:orcira:count:'+value}});
  }
  const no=fixture('threshold','no');
  change(no,{coverage});
  change(no,{items});
  change(no,{items:items.slice(1)},true);
  change(no,{coverage:{...coverage,complete:true,exhibitIds:[]}});
});

test('person identification and reproduced analysis require independent material and origins',()=>{
  for(const key of ['actor-test','artifact-risk']){
    check(fixture(key),false);
    const t=fixture(key,'yes',2);
    for(const field of ['recordId','materialId','sourceFamily']){
      const refs=structuredClone(t.refs);
      refs[1].metadata[field]=refs[0].metadata[field];
      check(t,false,{refs});
      delete refs[1].metadata[field];
      check(t,false,{refs});
    }
    for(const fields of [{locator:'same'},{integrity:{digest:'same'}}]){
      check(t,false,{refs:t.refs.map(ref=>({...ref,...fields}))});
    }
    change(t,{exhibitIds:['E0']});
  }
});

test('account evidence and an unidentified actor cannot identify or exclude a person',()=>{
  const t=fixture('actor-test','yes',2);
  for(const fields of [{status:'account'},{delegationResolved:false},{unattendedExcluded:false},
    {observedAt:outside},{roleId:'another'}])change(t,fields);
  const no=fixture('actor-test','no');
  for(const fields of [{status:'unidentified'},{authoritative:false},{exclusionId:''}])change(no,fields);
});

test('display requires actual visibility or a complete exclusion, with no reading claim',()=>{
  const t=fixture('display');
  for(const fields of [{status:'available'},{observedAt:outside},{read:true},{itemId:'other'}])change(t,fields);
  change(fixture('display','no'),{complete:false});
});

test('file provenance requires a trace, and an earlier file or complete exclusion can disprove it',()=>{
  const t=fixture('part-trace');
  for(const fields of [{kind:'hash'},{traceId:''},{deliveredAt:end,createdAt:start},
    {createdAt:outside},{attachmentId:'other'}])change(t,fields);
  change(t,{kind:'extraction'},true);
  const no=fixture('part-trace','no');
  change(no,{complete:false});
  const {complete,...rest}=no.facts;
  const predates={...rest,status:'predates',createdAt:start,deliveredAt:end};
  check(no,true,{facts:predates});
  check(no,false,{facts:{...predates,createdAt:end}});
});

test('risk is bounded to a criterion and assessed alternative using observations or reproduction',()=>{
  const t=fixture('artifact-risk','yes',2);
  for(const fields of [{method:'reputation'},{alternative:'supported'},{reproduced:false},
    {analysisId:''},{safe:true}])change(t,fields);
  const no=fixture('artifact-risk','no',2);
  change(no,{complete:false});
  change(no,{alternative:'unknown'});
  for(const answer of ['yes','no']){
    const single=fixture('artifact-risk',answer);
    const {analysisId,reproduced,...facts}=single.facts;
    const observed={...facts,method:'observed-behavior',observedAt:end,observationId:'finding-1'};
    check(single,true,{facts:observed});
    check(single,false,{facts:{...observed,observedAt:outside}});
    check(single,false,{facts:{...observed,observationId:''}});
  }
});
