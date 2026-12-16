// Project data may be re-used only with a pinned archive. Keep the claim
// narrower than service availability. Check only the typed Core observation.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {isDeepStrictEqual} from 'node:util';
import assert from 'node:assert/strict';
import {verifyFacts as baseline} from '../../v11/evidence.mjs';
import {verifyFacts as candidate} from '../../v12/evidence.mjs';

const DAY=86400000, HOUR=3600000;
const iso=ms=>new Date(ms).toISOString();
const utc=ms=>iso(ms).slice(0,13).replace(/[-T]/g,'');
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const result={Y:'yes',N:'no',U:'unknown'};
const pins={};
for(const v of ['11','12']){
  const bytes=readFileSync(new URL('../../v'+v+'/shared/core.definition.json',import.meta.url));
  pins[v]=sha(bytes);
  const graph=JSON.parse(bytes);
  const measure='urn:orcira:core:exceeds', effect='urn:orcira:core:service-effect';
  assert.equal(graph.questions.find(row=>row.id===measure).metadata.resultProfile,'exceeds');
  for(const q of [measure,effect]) assert(graph.entryQuestionIds.includes(q));
  assert(!graph.transitions.some(t=>[measure,effect].includes(t.sourceQuestionId)
    &&[effect,measure].includes(t.targetQuestionId)));
}

function envelope(lang,t,counts){
  assert.equal(counts.length,5);
  const subject='urn:project:'+lang;
  const unitId='urn:unit:pageviews';
  const populationId=subject+':all-access:user';
  const b={subject,populationId,unitId,leftMetricId:'urn:metric:weekly-median-four-fifths',
           rightMetricId:'urn:metric:observed'};
  const window={status:'bounded',start:iso(t-28*DAY),end:iso(t+HOUR-1)};
  const ids=counts.map((_,n)=>populationId+':'+utc(t-n*7*DAY));
  const refs=ids.map(exhibitId=>({type:'EvidenceReference',metadata:{exhibitId}}));
  function measure(metricId,num,exhibitIds){
    return {subject,populationId,unitId,metricId,window,exhibitIds,
      scale:1,denominator:5,lower:num,upper:num};
  }
  if(!counts.every(n=>Number.isSafeInteger(n)&&n>=0&&n<=Number.MAX_SAFE_INTEGER/200)){
    return {answer:'unknown',b,window,facts:{status:'unresolved'},refs:refs.filter((_,i)=>counts[i]!=null)};
  }
  const ordered=counts.slice(1).sort((a,b)=>a-b);
  const middle=ordered[1]+ordered[2];
  if(!middle)return {answer:'unknown',b,window,facts:{status:'unresolved'},refs};
  const left=measure(b.leftMetricId,2*middle,ids.slice(1));
  const right=measure(b.rightMetricId,5*counts[0],[ids[0]]);
  return {answer:left.lower>right.upper?'yes':'no',b,window,facts:{left,right},refs};
}
function accept(fn,{answer,b,window,facts,refs}){
  return fn('exceeds',answer,b,window,facts,refs);
}
function certify(fn,submission,expected){
  return isDeepStrictEqual(submission,expected)&&accept(fn,submission);
}

function challenge(){
  const t=Date.UTC(2021,5,1);
  const rows=[79,90,100,100,110];
  const right=envelope('en',t,rows);
  const stale=envelope('en',t,[81,...rows.slice(1)]);
  const crossed=envelope('en',t,[80,...rows.slice(1)]);
  assert.equal(crossed.answer,'no');
  const gaps=envelope('en',t,[null,...rows.slice(1)]);
  assert.equal(gaps.answer,'unknown');
  const counters={typedReject:0,typedAccept:0,sourceMismatchBlocked:0,changedAndRenewed:0};
  for(const fn of [baseline,candidate]){
    for(const v of [right,stale,crossed,gaps])assert(accept(fn,v));
    for(const mutate of [
      v=>{v.facts.left.populationId='urn:other';},
      v=>{v.facts.right.window={...v.window,start:iso(t)};},
      v=>{v.facts.right.denominator=6;},
      v=>{v.facts.left.exhibitIds.push(v.facts.left.exhibitIds[0]);},
      v=>{v.facts.left.lower=0;},
      v=>{v.facts.right.upper=v.facts.left.lower;},
      v=>{v.answer='no';}
    ]){
      const v=structuredClone(right); mutate(v);
      assert(!accept(fn,v));counters.typedReject++;
    }
    // Each is internally consistent, but it answers from different evidence.
    for(const v of [stale,envelope('es',t,rows),envelope('en',t-HOUR,rows),gaps]){
      assert(accept(fn,v));counters.typedAccept++;
      assert(!certify(fn,v,right));counters.sourceMismatchBlocked++;
    }
    for(const change of [81,77]){
      const current=envelope('en',t,[change,...rows.slice(1)]);
      assert(!certify(fn,right,current));assert(certify(fn,current,current));
      counters.changedAndRenewed++;
    }
  }
  return counters;
}

function run(dir,expected,study){
  const stats={pins,checks:challenge(),hours:0,unresolved:0,ties:0,typed:0,wrongDefiniteRejected:0};
  for(const lang of ['en','es','de']){
    const series=new Map();
    for(let y=2016;y<2026;y++){
      const file=lang+'-'+y+'.json',bytes=readFileSync(join(dir,file));
      assert.equal(sha(bytes),study.sources.receipts[file].sha256);
      for(const row of JSON.parse(bytes).items){
        assert.equal(row.project,lang+'.wikipedia');
        assert.equal(row.access,'all-access');assert.equal(row.agent,'user');
        assert.equal(row.granularity,'hourly');
        assert(!series.has(row.timestamp));series.set(row.timestamp,row.views);
      }
    }
    let i=0;
    for(let t=Date.UTC(2017,0,1);t<Date.UTC(2026,0,1);t+=HOUR){
      const counts=[0,1,2,3,4].map(n=>series.get(utc(t-7*n*DAY)));
      const ex=envelope(lang,t,counts);
      const want=result[expected.hourly[lang][i++]];
      assert.equal(ex.answer,want);stats.hours++;
      if(want==='unknown')stats.unresolved++;
      else if(ex.facts.left.lower===ex.facts.right.lower)stats.ties++;
      for(const fn of [baseline,candidate]){
        assert(accept(fn,ex));stats.typed++;
        for(const claim of ['yes','no']){
          if(want===claim)continue;
          assert(!accept(fn,{...ex,answer:claim}));stats.wrongDefiniteRejected++;
        }
      }
    }
    assert.equal(i,expected.hourly[lang].length);
  }
  return stats;
}
if(process.argv[2]==='test')console.log(challenge());
else{
  const [root,expected,study,out]=process.argv.slice(2);
  const read=file=>JSON.parse(readFileSync(file));
  const value=run(root,read(expected),read(study));
  writeFileSync(out,JSON.stringify(value,null,2)+'\n',{flag:'wx'});
}
