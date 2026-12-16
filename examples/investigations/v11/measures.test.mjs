import assert from 'node:assert/strict';
import test from 'node:test';
import {checkMeasure,exampleMeasure} from './measures.mjs';

const window={status:'bounded',start:'2026-01-01T00:00:00Z',end:'2026-01-01T00:30:00Z'};
const later='2026-01-01T00:30:00.001Z';
const populationId='urn:population:P';
const claim=n=>'urn:orcira:count:'+n;
const bindings={
  'entity-count':{populationId,entityKind:'urn:kind:device',identityRule:'urn:rule:serial',countClaim:claim(2)},
  exceeds:{leftMetricId:'urn:metric:A',rightMetricId:'urn:metric:B',unitId:'urn:unit:items',populationId},
  'field-present':{artifactId:'urn:artifact:A',revisionId:'urn:revision:1',fieldId:'urn:field:address'},
  partition:{populationId,groupId:'urn:group:G',activityId:'urn:activity:contributions'}
};
function fixture(key,answer='yes',custom={}){
  const b={subject:'urn:subject:S',...bindings[key],...custom};
  const refs=['A','B'].map(exhibitId=>({type:'EvidenceReference',metadata:{exhibitId}}));
  return {key,answer,b,window,refs,facts:exampleMeasure(key,answer,b,window,refs)};
}
function check(t,expected,patch={}){
  const {key,answer,b,window,facts,refs}={...t,...patch};
  assert.equal(checkMeasure(key,answer,b,window,facts,refs),expected,key+' '+answer);
}
function edit(t,path,changes,expected=false){
  const facts=structuredClone(t.facts);
  Object.assign(path.split('.').reduce((obj,k)=>obj[k],facts),changes);
  check(t,expected,{facts});
}
function decision(t,expected){
  for(const answer of ['yes','no'])check(t,answer===expected,{answer});
}

test('every outcome binds valid identifiers, a bounded interval and unique direct exhibits',()=>{
  for(const key of Object.keys(bindings))for(const answer of ['yes','no','unknown']){
    const t=fixture(key,answer),before=structuredClone(t);
    check(t,true);
    assert.deepEqual(t,before);
    for(const other of ['yes','no','unknown','other'])if(other!==answer)check(t,false,{answer:other});
    for(const facts of [null,[],false,{},'unresolved',{...t.facts,extra:true}])check(t,false,{facts});
    for(const refs of [null,[],[null],[{}],[t.refs[0],t.refs[0]],
      [{metadata:{exhibitId:' '}}],[{...t.refs[0],type:'Observation'}]])check(t,false,{refs});
    for(const b of [null,{},[],{...t.b,extra:'urn:id:extra'}])check(t,false,{b});
    for(const field of Object.keys(t.b)){
      for(const value of [null,'','bare','urn:x:bad value','urn:x:%ZZ'])check(t,false,{b:{...t.b,[field]:value}});
      if(answer!=='unknown')check(t,false,{b:{...t.b,[field]:'urn:scope:other'}});
    }
    for(const w of [null,{...window,status:'open'},{...window,precision:42},{...window,extra:true},
      {...window,start:'2026-02-30T00:00:00Z'},{...window,start:later}])check(t,false,{window:w});
    if(answer==='unknown')continue;
    check(t,false,{refs:t.refs.slice(1)});
    check(t,false,{refs:[...t.refs,{metadata:{exhibitId:'extra'}}]});
    check(t,false,{window:{...window,end:later}});
  }
  check(fixture('exceeds','unknown'),false,{key:'unregistered'});
  assert.throws(()=>fixture('unregistered'),/Unexpected measure/);
});

test('precision forms part of the cited interval, including for a single direct exhibit',()=>{
  const t=fixture('partition','no',{groupId:'urn:group:other'});
  t.refs=t.refs.slice(0,1);
  t.window={...window,precision:'second'};
  t.facts=exampleMeasure(t.key,t.answer,t.b,t.window,t.refs);
  check(t,true);
  edit(t,'allocations.1',{window});
  check(t,false,{window:{...window,precision:'minute'}});
});

test('each row requires its own scoped evidence and the full visit interval',()=>{
  const paths={'entity-count':['coverage','rows.0'],exceeds:['left','right'],
    'field-present':['coverage','fields.0'],partition:['coverage','allocations.0','allocations.1']};
  for(const [key,rows] of Object.entries(paths)){
    const t=fixture(key);
    for(const row of rows){
      for(const exhibitIds of [undefined,[],['A','A'],['other'],'A'])edit(t,row,{exhibitIds});
      edit(t,row,{exhibitIds:['A']},true);
      edit(t,row,{subject:'urn:subject:other'});
      edit(t,row,{window:{...window,end:later}});
      edit(t,row,{extra:true});
      if(row==='coverage')edit(t,row,{complete:1});
    }
  }
});

test('entity counts require canonical safe targets and permit an empty population',()=>{
  for(const n of ['','01','-1','+1','1e1','1.1','9007199254740992']){
    check(fixture('entity-count','unknown',{countClaim:claim(n)}),false);
  }
  const large={countClaim:claim(Number.MAX_SAFE_INTEGER)};
  check(fixture('entity-count','no',large),true);
  // The fixture builder must not allocate an unbounded synthetic roster.
  assert.throws(()=>fixture('entity-count','yes',large),RangeError);
  for(const answer of ['yes','no']){
    const t=fixture('entity-count',answer,{countClaim:claim(0)});
    check(t,true);
    edit(t,'coverage',{complete:false},answer==='no');
  }
});

test('stable entity keys collapse copies while conflicting, unscoped or unverified rows never add members',()=>{
  const t=fixture('entity-count'),f=t.facts;
  f.rows.push({...f.rows[0]},{...f.rows[1],rowId:'urn:row:copy'});
  f.coverage.rowCount=4;
  decision(t,'yes');
  edit(t,'rows.2',{entityKey:'urn:entity:other'});
  edit(t,'rows.2',{observedAt:window.end});
  edit(t,'rows.3',{observedAt:window.end},true);
  for(const bad of [{observedAt:later},{identityRule:'urn:rule:other'},{entityKind:'urn:kind:person'},
    {populationId:'urn:population:other'},{entityKey:'display name'},{stable:false},{stable:1},{rowId:null}]){
    edit(t,'rows.3',bad);
  }
  edit(t,'coverage',{rowCount:2});
  f.rows[3].entityKey='urn:entity:third';
  decision(t,'no');
});

test('only a verified excess can disprove equality with incomplete coverage or unresolved identities',()=>{
  for(const n of [1,2,3])for(const complete of [true,false])for(const unresolved of [true,false]){
    const t=fixture('entity-count','yes',{countClaim:claim(n)}),f=t.facts;
    f.rows=fixture('entity-count').facts.rows.map(row=>({...row,countClaim:claim(n)}));
    if(unresolved)f.rows.push({...f.rows[0],rowId:'urn:row:unresolved',stable:false,entityKey:null});
    Object.assign(f.coverage,{complete,rowCount:f.rows.length});
    const expected=n===1?'no':(!complete||unresolved)?'unknown':n===2?'yes':'no';
    decision(t,expected);
  }
});

test('strict comparison agrees with every possible pairing of small inclusive integer ranges',()=>{
  const t=fixture('exceeds'),{left,right}=t.facts;
  for(let a=-2;a<=2;a++)for(let b=a;b<=2;b++)for(let c=-2;c<=2;c++)for(let d=c;d<=2;d++){
    Object.assign(left,{lower:a,upper:b});
    Object.assign(right,{lower:c,upper:d});
    const answers=new Set();
    for(let x=a;x<=b;x++)for(let y=c;y<=d;y++)answers.add(x>y?'yes':'no');
    decision(t,answers.size===1?[...answers][0]:'unknown');
  }
});

test('comparison requires distinct metrics, compatible scales, denominators, units and valid bounds',()=>{
  const t=fixture('exceeds'),{left,right}=t.facts;
  check(fixture('exceeds','unknown',{rightMetricId:left.metricId}),false);
  for(const side of ['left','right']){
    for(const changes of [{unitId:'urn:unit:other'},{populationId:'urn:population:other'},
      {metricId:side==='left'?right.metricId:left.metricId},{scale:2},{denominator:2},{lower:9,upper:8}]){
      edit(t,side,changes);
    }
    for(const field of ['lower','upper','scale','denominator']){
      for(const value of ['6',null,NaN,Infinity,-Infinity,Number.MAX_SAFE_INTEGER+1])edit(t,side,{[field]:value});
    }
  }
  for(const scale of [0,-1]){
    left.scale=right.scale=scale;
    decision(t,'unknown');
  }
  left.scale=right.scale=100;
  left.denominator=right.denominator=42;
  left.lower=right.upper+0.01;
  decision(t,'yes');
  left.lower=right.upper;
  decision(t,'unknown');
  left.denominator=right.denominator=0;
  left.lower=5;
  decision(t,'unknown');
});

test('only populated stored fields establish presence, and absence requires verified complete coverage',()=>{
  const t=fixture('field-present'),f=t.facts;
  for(const value of [0,false,true,4.5,'0','  a  '])edit(t,'fields.0',{value},true);
  for(const value of ['',null,' \t\n ']){
    f.fields[0].value=value;
    f.coverage.complete=false;
    decision(t,'unknown');
    f.coverage.complete=true;
    decision(t,'no');
  }
  for(const value of [{},['value'],undefined,Infinity,NaN]){
    f.fields[0].value=value;
    decision(t,'unknown');
  }
  f.fields[0].value='';
  f.fields.push({...f.fields[0],rowId:'urn:row:2',value:0});
  f.coverage.fieldCount=2;
  decision(t,'yes');
  for(const changes of [{rowId:f.fields[0].rowId},{observedAt:later},{artifactId:'urn:other:artifact'},
    {revisionId:'urn:other:revision'},{fieldId:'urn:other:field'}])edit(t,'fields.1',changes);
  const no=fixture('field-present','no');
  edit(no,'coverage',{complete:false});
  for(const item of [t,no])for(const bad of [{verified:false},{source:'template'},{source:'preview'},{fieldCount:1}]){
    edit(item,'coverage',bad);
  }
});

test('partition reconciles the full exclusive allocation and single-credit activity counts for both outcomes',()=>{
  for(const answer of ['yes','no']){
    const t=fixture('partition',answer),{coverage,allocations}=t.facts;
    for(const bad of [{exclusive:false},{exhaustive:false},{singleCredit:false},
      {populationCount:2},{groupCount:1},{activityCount:2}])edit(t,'coverage',bad);
    edit(t,'coverage',{complete:false},answer==='yes');
    edit(t,'allocations.0',{groupId:'urn:group:missing'});
    edit(t,'allocations.1',{groupId:t.b.groupId});
    for(const changes of [{activityId:'urn:activity:other'},{populationId:'urn:population:other'},
      {memberCount:0},{contributions:0.5},{contributions:-1},{memberCount:'1'}])edit(t,'allocations.1',changes);
    allocations.reverse();
    decision(t,answer);
    // Even when the totals reconcile, a group with no members cannot contribute.
    allocations.find(r=>r.contributions).memberCount=0;
    coverage.populationCount=allocations.reduce((n,r)=>n+r.memberCount,0);
    decision(t,'unknown');
  }
});

test('partition distinguishes zero credit from an omitted group and permits repeat contributions by a member',()=>{
  const t=fixture('partition','no'),{coverage,allocations}=t.facts;
  coverage.activityCount=allocations[1].contributions=0;
  decision(t,'no');
  coverage.activityCount=allocations[0].contributions=7;
  decision(t,'yes');
  coverage.activityCount=allocations[0].contributions=Number.MAX_SAFE_INTEGER;
  decision(t,'yes');
  allocations[1].contributions=1;
  decision(t,'unknown');
  coverage.activityCount=Number.MAX_SAFE_INTEGER+1;
  decision(t,'unknown');
});
