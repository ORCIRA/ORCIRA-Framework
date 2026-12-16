import test from 'node:test';
import assert from 'node:assert/strict';
import {build,graph,edges,pathTo,check} from './fixtures.mjs';
import {navigation} from './eligibility.mjs';
test('every tightened connection requires a matching directly cited premise',()=>{
  for(const edge of edges.filter(e=>e.metadata.leadTest)){
    const t=build(edge.id.split(':').pop(),{path:[...pathTo(edge.sourceQuestionId),edge],end:'unknown'});
    const to=t.record.entries.filter(e=>e.type==='QuestionInstance').at(-1);
    const lead=t.plan.visits[to.id].lead,w=lead.premise;
    assert.equal(check(t).status,'pass',edge.id);
    const menu=navigation(t.record.entries,lead.from);
    const choice=menu.groups.flatMap(g=>g.options.flatMap(o=>o.routes)).find(r=>r.edge===edge.id);
    assert.equal(choice.prerequisite,edge.metadata.leadBasis);
    delete lead.premise;
    assert.equal(check(t).status,'review',edge.id);
    lead.premise=w;
    for(const id of [w.source,w.target]){
      const record=t.record.entries.find(e=>e.id===id);
      const assoc=record.metadata.pivots.find(p=>p.to===to.id);
      for(const key of ['namespace','key','event','bindings','window','edge','role','test']){
        const old=assoc[key];
        assoc[key]='different';
        assert.equal(check(t).status,'review',edge.id+' '+key);
        assoc[key]=old;
      }
    }
  }
});
test('every guarded next step and stop is preserved in the grouped menu',()=>{
  let links=0;
  for(const q of graph.questions)for(const outcome of ['yes','no','unknown']){
    const v={type:'QuestionInstance',questionId:q.id,id:'v',metadata:{}};
    const m=navigation([v,{type:'Assessment',id:'a',targetInstanceId:v.id,outcome}],'a');
    const direct=m.groups.flatMap(g=>g.options.flatMap(o=>o.routes.map(r=>r.edge)));
    assert.deepEqual(direct.sort(),edges.filter(e=>e.sourceQuestionId===q.id&&e.guardOutcome===outcome).map(e=>e.id).sort());
    links+=direct.length;
  }
  assert.equal(links,edges.length);
});

import {screenLead} from './eligibility.mjs';

test('check applicability separately from the next answer on every route',()=>{
  for(const e of edges){
    const path=[...pathTo(e.sourceQuestionId),e];
    const {record}=build('scope',{path,end:'unknown'});
    const rows=record.entries.filter(v=>v.type==='QuestionInstance').slice(-2);
    const [src,dst]=rows.map((v,i)=>({questionId:v.questionId,bindings:v.subjectBindings,eventId:v.metadata.eventId,
      window:v.timeContext,outcome:e.guardOutcome,independentMatchId:'proof',linkExhibitId:'link',
      discriminator:{namespace:'issuers/east',key:'k17',exhibitId:'e'+i,resolved:true}}));
    const check=()=>screenLead(e.id,src,dst);
    assert.equal(check().status,'candidate',e.id);
    for(const [key,value]of [['namespace','issuers/west'],['key','other'],['resolved',false],['exhibitId','']]){
      const save=dst.discriminator[key];dst.discriminator[key]=value;
      assert.equal(check().status,'unbound');
      assert.equal('answer'in check(),false);
      dst.discriminator[key]=save;
    }
  }
});
