import assert from 'node:assert/strict';
import test from 'node:test';
import {graph,edges,build,pre} from './fixtures.mjs';
import {eligibleResumes,nextQuestions,navigation} from './eligibility.mjs';

test('every resumable test is discoverable from earlier proof alone, including isolated metrics',()=>{
  let count=0,isolated=0;
  for(const root of graph.entryQuestionIds.filter(k=>pre(k).length)){
    const {record}=build('ready-'+count,{root});
    const v=record.entries.filter(e=>e.type==='QuestionInstance').at(-1);
    const history=record.entries.slice(0,record.entries.indexOf(v));
    const source=history.find(x=>x.type==='QuestionInstance');
    const find=()=>eligibleResumes(history,source.id).find(item=>item.id===root);
    assert.deepEqual(find().candidates,v.metadata.resume);
    for(const proof of Object.values(v.metadata.resume).flat()){
      const a=history.find(x=>x.id===proof);
      for(const wrong of ['no','unknown']){a.outcome=wrong;assert.equal(find(),undefined)}
      a.outcome='yes';
      history.push({id:'supersession',supersedes:{entryId:proof}});
      assert.equal(find(),undefined);
      history.pop();
    }
    count++;
    if(!edges.some(e=>e.sourceQuestionId===root||e.targetQuestionId===root))isolated++;
  }
  assert.equal(count,247);
  assert.equal(isolated,27);
});

test('do not pool an assessment across subjects, sources, records, events, graphs or time',async()=>{
  const root='urn:orcira:core:Q505';
  const {record,plan}=build('split',{root});
  const [source,validation]=record.entries.filter(e=>e.type==='QuestionInstance');
  const find=()=>eligibleResumes(record.entries,source.id).find(item=>item.id===root);
  assert.ok(find());
  for(const [obj,key] of [[validation,'metadata'],[validation,'timeContext'],[validation,'subjectBindings'],[validation,'definitionRef']]){
    for(const field of key==='metadata'?['eventId','sourceFamily','recordId']:[{timeContext:'end',subjectBindings:'subject',definitionRef:'sha256'}[key]]){
      const old=obj[key];
      obj[key]={...old,[field]:'urn:changed'};
      assert.equal(find(),undefined);
      obj[key]=old;
    }
  }
  // A structural proof fixture alone has no checked final conclusions.
  assert.equal((await nextQuestions(record,plan,'missing')).status,'review');
});

test('grouping conserves every direct route and resume across all specialist histories',()=>{
  const assessed=new Set();
  for(const root of graph.entryQuestionIds.filter(k=>pre(k).length)){
    const {record}=build('menu-'+assessed.size,{root});
    const current=record.entries.filter(e=>e.type==='QuestionInstance').at(-1);
    const prior=record.entries.slice(0,record.entries.indexOf(current));
    const a=prior.filter(e=>e.type==='Assessment').at(-1);
    const v=prior.find(e=>e.id===a.targetInstanceId);
    const menu=navigation(prior,a.id);
    assert.equal(menu.autoSelect,false);
    const resumes=eligibleResumes(prior,v.id);
    const direct=edges.filter(e=>e.sourceQuestionId===v.questionId&&e.guardOutcome===a.outcome);
    const routes=menu.groups.flatMap(g=>g.options.flatMap(o=>o.routes));
    assert.deepEqual(routes.map(r=>r.edge??r.id).sort(),[...direct.map(e=>e.id),...resumes.map(r=>r.id)].sort());
    assert.ok(routes.some(r=>r.id===root));
    assert.ok(menu.groups.filter(g=>g.options.some(o=>o.routes.some(r=>!r.edge))).length<=10);
    assert.ok(routes.every(r=>r.evidence));
    assessed.add(root);
  }
  assert.equal(assessed.size,247);
});

test('retain both routes for identical wording, flag validation and distinguish revisits',()=>{
  const root='urn:orcira:core:Q227';
  const fork=edges.filter(e=>['Q1-yes-Q157','Q1-yes-Q155'].includes(e.id.split(':').at(-1)));
  const {record}=build('menu227',{fork,end:'yes'});
  const find=id=>record.entries.find(v=>v.questionId?.endsWith(':'+id));
  const ask=id=>navigation(record.entries,record.entries.find(a=>a.type==='Assessment'&&a.targetInstanceId===find(id).id).id);
  const options=ask('Q157').groups.flatMap(g=>g.options);
  const choice=options.find(c=>c.routes.some(r=>r.id===root));
  assert.deepEqual(choice.routes.map(r=>[r.id.split(':').at(-1),r.priorVisit]),[['Q171',false],['Q227',false]]);
  const revisited=build('again',{root}).record.entries;
  const menu=navigation(revisited,revisited.find(e=>e.type==='Assessment').id);
  assert.ok(menu.groups.flatMap(g=>g.options.flatMap(o=>o.routes)).some(r=>r.id===root&&r.priorVisit));
  const baseline=ask('Q1').groups.flatMap(g=>g.options.flatMap(o=>o.routes)).find(r=>r.id.endsWith(':Q143'));
  assert.equal(baseline.needsValidationForYesOrNo,true);
  assert.deepEqual(baseline.requiredContext,['comparatorId']);
  assert.equal(navigation(record.entries,'missing').status,'review');
});

test('all source answers offer exactly the guarded transitions, including every stop',()=>{
  let outcomes=0,stops=0;
  for(const q of graph.questions){
    const root=q.id;
    // A minimal local menu input, not a record for exchange validation.
    const visit={id:'v',type:'QuestionInstance',questionId:root,definitionRef:{sha256:'local'},metadata:{}};
    for(const outcome of ['yes','no','unknown']){
      const a={id:'a',type:'Assessment',outcome,targetInstanceId:'v'};
      const {groups}=navigation([visit,a],'a');
      const direct=groups.flatMap(g=>g.options.flatMap(o=>o.routes.map(r=>r.edge)));
      assert.deepEqual(direct.sort(),edges.filter(e=>e.sourceQuestionId===root&&e.guardOutcome===outcome).map(e=>e.id).sort());
      if(!direct.length)stops++;
      outcomes++;
    }
  }
  assert.deepEqual([outcomes,stops],[1572,708]);
});
