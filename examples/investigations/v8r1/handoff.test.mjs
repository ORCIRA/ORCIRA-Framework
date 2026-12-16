import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync,execFileSync} from 'node:child_process';
import {auditCase,leadOptions} from '../v8/analyst.mjs';
import {handoffReview,handoffDigest} from './handoff.mjs';
import {graph,pin} from './fixtures.mjs';

const load=p=>JSON.parse(readFileSync(new URL(p,import.meta.url)));
const packets=load('../v8/trial/inputs/evidence.json');
const example=()=>load('./practice-P03.json');
const check=r=>handoffReview(graph,r,auditCase(graph,packets.find(p=>p.id===r.id),r));
const local=p=>fileURLToPath(new URL(p,import.meta.url));
function temporary(t){
  const dir=mkdtempSync(join(tmpdir(),'orcira-retest-'));
  t.after(()=>rmSync(dir,{recursive:true,force:true}));
  return dir;
}

test('handoff requires all five decisions and links to valid findings',()=>{
  const r=example();assert(check(r).ready);
  for(const k of Object.keys(r.handoff)){
    const x=example();delete x.handoff[k];assert(!check(x).ready);
    for(const v of [[0],[8],['1'],[1,1],[1.2],null,false]){
      const m=example();m.handoff[k]=v;assert(!check(m).ready);
    }
  }
  for(const k of ['attribution','scope','evidence']){
    const x=example();x.handoff[k]=[];assert(!check(x).ready);
  }
  const incomplete=example();incomplete.handoff.evidence.pop();assert(!check(incomplete).ready);
  const broken=example();broken.findings[0].via=[];assert(!check(broken).ready);
  const wrong=example();wrong.handoff.authorize=[2];assert(!check(wrong).ready);
  const group=load('trial/observations/E.json')[0];
  assert(check(group).ready);group.handoff.coverage=[];assert(!check(group).ready);
});

test('checking a shared account offers an attribution question, never a person',()=>{
  const r=example();
  assert(!leadOptions(graph,r,1).eligible.some(x=>x.q==='operator'));
  const second=leadOptions(graph,r,2);
  assert(second.eligible.some(x=>x.q==='operator'));
  assert(!second.autoSelect);
  assert.equal(r.steps[2].a,'unknown');
  assert.equal(leadOptions(graph,r,3).default,'pause-lead');
  for(const a of ['unknown','no']){
    r.steps[1].a=a;
    assert(!leadOptions(graph,r,2).eligible.some(x=>x.q==='operator'));
    assert(!check(r).ready);
  }
});

test('content digest covers evidence, graph, review, claims and routes',async()=>{
  const r=example(),packet=packets[2];
  const hash=await handoffDigest(pin.sha256,packet,r);
  assert.equal(hash,await handoffDigest(pin.sha256,packet,Object.fromEntries(Object.entries(r).reverse())));
  assert.notEqual(hash,await handoffDigest(pin.sha256,{...packet,exhibits:[]},r));
  assert.notEqual(hash,await handoffDigest('wrong',packet,r));
  for(const mutate of [m=>m.handoff.attribution.pop(),m=>m.findings[0].claim+=' change',
    m=>m.steps[0].refs.pop(),m=>m.steps[1].from=0,m=>m.steps[2].reopen='different evidence']){
    const m=example();mutate(m);assert.notEqual(hash,await handoffDigest(pin.sha256,packet,m));
  }
});

test('CLI accepts drafts, rejects premature handoff and detects stale reviewed records',t=>{
  const file=join(temporary(t),'case.json');
  const invoke=(record,mode)=>{
    writeFileSync(file,JSON.stringify(record));
    return spawnSync(process.execPath,[local('agent.mjs'),file,...(mode?[mode]:[])],{encoding:'utf8'});
  };
  const r=example(),draft=example();delete draft.handoff;
  assert.equal(invoke(draft).status,0);
  assert.equal(invoke(draft,'--finalize').status,1);
  assert.equal(invoke(r,'--check').status,1);
  const reviewed=JSON.parse(invoke(r,'--finalize').stdout);
  assert.equal(invoke(reviewed,'--check').status,0);
  reviewed.steps[2].gap+=' edited';
  assert.equal(invoke(reviewed,'--check').status,1);
  assert.equal(invoke({...r,version:'4.0.0-draft.8'},'--finalize').status,1);
});

test('sealed masked rerun reproduces frozen, rescored and fresh answers including losses',t=>{
  const output=temporary(t);
  execFileSync(process.execPath,[local('trial/study.mjs'),output]);
  const read=name=>JSON.parse(readFileSync(join(output,'study',name+'.json')));
  const report=read('recovery'),s=read('summary');
  assert.deepEqual(['frozen7','frozen8','rescored7','rescored8','fresh7','revised8'].map(k=>report.grades[k].supported),
    [136,120,136,124,134,143]);
  const f=report.frozenComparison;
  assert.deepEqual([f.shortfall,f.recovered,f.originalAdvantage,f.gainsBeyondShortfall,f.newLosses,f.netChange],
    [17,17,1,6,0,23]);
  assert.deepEqual(s.errors,[]);assert.deepEqual(s.missingRosters,[]);
  assert.equal(s.history,132);assert.equal(s.flags.length,7);
  const {7:a,8:b}=s.totals;
  assert.deepEqual([a.visits,b.visits,a.traceable,b.traceable,b.reviewed,b.direct],[299,151,134,143,48,4]);
  assert.equal(read('ratings').length,192);
  assert.equal(read('claims').length,36);
});
