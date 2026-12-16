import assert from 'node:assert/strict';
import test from 'node:test';
import {checkAggregate,exampleAggregate} from './totals.mjs';

const start='2026-01-01T00:00:00Z',end='2026-01-01T00:30:00Z';
const cutoff='2026-01-01T00:08:00Z',later='2026-01-01T00:08:00.001Z';
const window={status:'bounded',start,end};
const bindings={
  quantity:{ledgerId:'urn:ledger:A',populationId:'urn:population:1',unitId:'urn:unit:items',
    cutoffId:'urn:orcira:asof:'+cutoff,totalId:'urn:orcira:count:32'},
  overlap:{leftSetId:'urn:set:L',rightSetId:'urn:set:R',identityRule:'urn:rule:stable-key'},
  'all-members':{populationId:'urn:population:1',criterionId:'urn:criterion:1'}
};
function fixture(key,answer='yes',custom={}){
  const b={subject:'urn:subject:1',...bindings[key],...custom};
  const refs=['A','B'].map(exhibitId=>({type:'EvidenceReference',metadata:{exhibitId}}));
  return {key,answer,b,window,refs,facts:exampleAggregate(key,answer,b,window,refs)};
}
function check(t,expected,changes={}){
  const {key,answer,b,window,facts,refs}={...t,...changes};
  assert.equal(checkAggregate(key,answer,b,window,facts,refs),expected,key+' '+answer);
}
function edit(t,path,fields,expected=false){
  const facts=structuredClone(t.facts);
  const row=path.split('.').reduce((value,k)=>value[k],facts);
  Object.assign(row,fields);
  check(t,expected,{facts});
}

test('all outcomes require valid bindings, window and distinct direct citations',()=>{
  for(const key of Object.keys(bindings))for(const answer of ['yes','no','unknown']){
    const t=fixture(key,answer);
    check(t,true);
    for(const other of ['yes','no','unknown','other'])if(other!==answer)check(t,false,{answer:other});
    for(const facts of [null,[],false,{},'unresolved',{...t.facts,extra:1}])check(t,false,{facts});
    for(const refs of [null,[],[null],[{}],[t.refs[0],t.refs[0]],
      [{metadata:{exhibitId:' '}}],[{...t.refs[0],type:'Observation'}]])check(t,false,{refs});
    for(const b of [null,{},[],{...t.b,other:'urn:a:b'}])check(t,false,{b});
    for(const field of Object.keys(t.b)){
      for(const value of [null,'','bad','urn:x:bad value','urn:x:%ZZ']){
        check(t,false,{b:{...t.b,[field]:value}});
      }
      if(answer!=='unknown')check(t,false,{b:{...t.b,[field]:'urn:scope:other'}});
    }
    for(const w of [undefined,{...window,status:'open'},{...window,precision:42},{...window,extra:true},{...window,start:'2026-02-30T00:00:00Z'},
      {...window,end:'2025-12-31T23:59:59Z'}])check(t,false,{window:w});
    if(answer==='unknown')continue;
    check(t,false,{refs:t.refs.slice(1)});
    check(t,false,{refs:[...t.refs,{metadata:{exhibitId:'unused'}}]});
    check(t,false,{window:{...window,end:later}});
  }
  check(fixture('overlap','unknown'),false,{key:'other'});
});

test('coverage and decisive records each require scoped citations and exact shapes',()=>{
  const paths={quantity:['coverage','receipts.0'],overlap:['left.coverage','left.members.0',
    'right.coverage','right.members.0'],'all-members':['coverage','members.0']};
  for(const [key,rows] of Object.entries(paths)){
    const t=fixture(key);
    for(const row of rows){
      for(const exhibitIds of [undefined,[],['A','A'],['other'],'A'])edit(t,row,{exhibitIds});
      edit(t,row,{subject:'urn:other:subject'});
      edit(t,row,{extra:'surprise'});
      edit(t,row,{exhibitIds:['A']},true);
      if(row.endsWith('coverage')){
        edit(t,row,{complete:1});
        edit(t,row,{window:{...window,start:cutoff}});
        edit(t,row,key==='quantity'?{receiptCount:2}:{memberCount:0});
      }
    }
  }
});

test('quantity validates canonical targets, inclusive cutoffs and zero',()=>{
  for(const value of ['0','9007199254740991'])for(const answer of ['yes','no']){
    check(fixture('quantity',answer,{totalId:'urn:orcira:count:'+value}),true);
  }
  for(const value of ['','01','-1','1.5','2e2','+8','9007199254740992']){
    check(fixture('quantity','unknown',{totalId:'urn:orcira:count:'+value}),false);
  }
  for(const time of [start,end,'2026-01-01T01:08:00+01:00']){
    check(fixture('quantity','yes',{cutoffId:'urn:orcira:asof:'+time}),true);
  }
  for(const time of ['2026-01-01T00:30:00.001Z','2025-12-31T23:59:59Z',
    '2026-01-01T00:01:00','2026-01-01T00:30:70Z']){
    check(fixture('quantity','unknown',{cutoffId:'urn:orcira:asof:'+time}),false);
  }
  const t=fixture('quantity','yes',{totalId:'urn:orcira:count:0'});
  t.facts.receipts=[];
  t.facts.coverage.receiptCount=0;
  check(t,true);
  edit(t,'coverage',{complete:false});
});

function ledger(){
  const t=fixture('quantity'),f=t.facts;
  const row=(id,units,inPopulation=true,observedAt=start)=>({...t.b,exhibitIds:['A'],
    receiptId:'urn:receipt:'+id,units,inPopulation,observedAt});
  const correction=(n,...args)=>({...row(...args),exhibitIds:['B'],correctionId:'urn:correction:'+n});
  f.receipts=[row(1,7),row(2,40),row(3,8,false),row(4,100),row(5,9,true,later)];
  // At cutoff receipt 1 holds 7, receipt 2 holds 16, receipt 3 joined with
  // 9, receipt 4 left and receipt 5 did not yet exist.
  f.corrections=[
    correction(1,2,16,true,'2026-01-01T01:08:00+01:00'),
    correction(2,2,6,true,'2026-01-01T00:01:00Z'),
    correction(3,3,9,true,cutoff),
    correction(4,4,100,false,cutoff),
    correction(5,1,17,true,later),
    correction(6,4,100,true,end)
  ];
  Object.assign(f.coverage,{receiptCount:5,correctionCount:6});
  return t;
}

test('quantity orders replacements per receipt, including membership changes and cutoff ties across receipts',()=>{
  const t=ledger(),snapshot=structuredClone(t);
  check(t,true);
  assert.deepEqual(t,snapshot);
  check(t,false,{answer:'no'});
  t.facts.corrections.reverse();
  check(t,true);
  t.facts.corrections.reverse();
  edit(t,'corrections.0',{units:15});
  edit(t,'corrections.2',{inPopulation:false});
  edit(t,'corrections.3',{inPopulation:true});
  edit(t,'corrections.4',{units:200},true);
  t.facts.corrections[0].units=15;
  check(t,true,{answer:'no'});
  t.answer='no';
  edit(t,'coverage',{complete:false});
});

test('quantity rejects reused, orphaned, ambiguous, missing, invalid and unsafe records',()=>{
  const t=ledger(),{receipts,corrections}=t.facts;
  edit(t,'coverage',{complete:false});
  edit(t,'coverage',{correctionCount:5});
  check(t,false,{facts:{...t.facts,corrections:corrections.slice(0,-1)}});
  edit(t,'receipts.3',{receiptId:receipts[0].receiptId});
  for(const fields of [{receiptId:'urn:receipt:missing'},{correctionId:corrections[1].correctionId},
    {correctionId:receipts[0].receiptId},{observedAt:start},{observedAt:corrections[1].observedAt},
    {exhibitIds:[]},{ledgerId:'urn:ledger:B'},{unitId:'urn:unit:different'}])edit(t,'corrections.0',fields);
  edit(t,'receipts.1',{observedAt:cutoff});
  for(const row of ['receipts.4','corrections.4']){
    for(const units of [-1,1.1,'9',null,Number.MAX_SAFE_INTEGER+1])edit(t,row,{units});
    for(const observedAt of ['2026-01-01T00:00:00','2026-01-01T00:30:00.001Z',null])edit(t,row,{observedAt});
    edit(t,row,{inPopulation:1});
    edit(t,row,{populationId:'urn:population:other'});
  }
  // Even a No needs a safely computable total.
  t.facts.receipts[0].units=Number.MAX_SAFE_INTEGER;
  check(t,false,{answer:'no'});
});

test('overlap needs a stable shared key or two complete disjoint inventories',()=>{
  const t=fixture('overlap'),{left,right}=t.facts;
  edit(t,'right.members.0',{memberKey:'urn:member:different'});
  edit(t,'right.members.0',{setId:left.coverage.setId});
  edit(t,'left.members.0',{identityRule:'urn:rule:display-name'});
  check(fixture('overlap','unknown',{rightSetId:left.coverage.setId}),false);
  right.members.push({...right.members[0]});
  right.coverage.memberCount++;
  check(t,false);
  const no=fixture('overlap','no');
  for(const side of ['left','right'])edit(no,side+'.coverage',{complete:false});
  edit(no,'right.members.0',{memberKey:left.members[0].memberKey});
  no.facts.left.members=[];
  no.facts.left.coverage.memberCount=0;
  check(no,true);
});

test('all-members needs a nonempty resolved population or an explicit qualifying exception',()=>{
  const t=fixture('all-members');
  edit(t,'coverage',{complete:false});
  for(const fields of [{qualifies:false},{qualifies:null},{met:null},{met:'true'}])edit(t,'members.0',fields);
  const f=t.facts;
  f.members.push({...f.members[0],memberId:'urn:member:2',qualifies:false,met:false});
  f.coverage.memberCount++;
  check(t,true);
  check(t,false,{answer:'no'});
  edit(t,'members.1',{qualifies:true});
  edit(t,'members.1',{qualifies:null});
  edit(t,'members.1',{qualifies:true,met:null});
  f.members[1].qualifies=true;
  f.coverage.complete=false;
  check(t,true,{answer:'no'});
  t.answer='no';
  edit(t,'members.0',{met:null},true);
  edit(t,'members.1',{memberId:f.members[0].memberId});
  edit(t,'members.1',{criterionId:'urn:criterion:other'});
  edit(t,'members.1',{qualifies:null});
  edit(t,'members.1',{met:null});
  f.coverage.complete=true;
  f.coverage.memberCount=0;
  f.members=[];
  for(const answer of ['yes','no'])check(t,false,{answer});
});

test('all 32 membership histories agree with snapshots at four cutoffs for every correction ordering',()=>{
  const units=[4,9,2,3,6],times=[start,start,'2026-01-01T00:02:00Z',cutoff,end];
  // Expected row positions for each receipt at each cutoff, determined by hand.
  for(const [a,b] of [[0,1],[2,1],[2,3],[4,3]])for(let mask=0;mask<32;mask++){
    const included=i=>Boolean(mask&(1<<i));
    const total=(included(a)?units[a]:0)+(included(b)?units[b]:0);
    const t=fixture('quantity','yes',{totalId:'urn:orcira:count:'+total,
      cutoffId:'urn:orcira:asof:'+times[Math.max(a,b)]});
    const rows=units.map((value,i)=>({...t.b,receiptId:'urn:receipt:'+(i%2),units:value,
      inPopulation:included(i),observedAt:times[i],exhibitIds:['A'],
      ...(i>=2?{correctionId:'urn:correction:'+i}:{})}));
    t.facts.receipts=rows.slice(0,2);
    Object.assign(t.facts.coverage,{receiptCount:2,correctionCount:3});
    for(const order of ['234','243','324','342','423','432']){
      t.facts.corrections=Array.from(order,i=>rows[i]);
      check(t,true);
      check(t,false,{answer:'no'});
    }
  }
});
