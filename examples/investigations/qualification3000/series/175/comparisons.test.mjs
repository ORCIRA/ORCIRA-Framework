// Standalone counterexamples for choosing a question. No change to the frozen Core.
import test from 'node:test'
import assert from 'node:assert/strict'
import {verifyFacts} from '../../../v17/evidence.mjs'
import {exampleMeasure} from '../../../v11/measures.mjs'

const window={status:'bounded',start:'2026-03-01T00:00:00Z',end:'2026-03-01T01:00:00Z'}
const refs=['A','B'].map(exhibitId=>({type:'EvidenceReference',metadata:{exhibitId}}))
const scope={subject:'urn:subject:sample',populationId:'urn:population:1',unitId:'urn:unit:items',
  leftMetricId:'urn:metric:left',rightMetricId:'urn:metric:right'}
function greater([a,b],[low,high],reverse=false,change={}){
  const bindings=reverse ? {...scope,leftMetricId:scope.rightMetricId,rightMetricId:scope.leftMetricId}:scope
  const row=exampleMeasure('exceeds','yes',bindings,window,refs)
  Object.assign(row.left,{lower:a,upper:b})
  Object.assign(row.right,{lower:low,upper:high},change)
  const accepted=['yes','no'].filter(v=>verifyFacts('exceeds',v,bindings,window,row,refs))
  assert.ok(accepted.length<=1)
  return accepted[0]??'unknown'
}
function equality(x,y){
  const first=greater(x,y)
  const second=greater(y,x,true)
  if(first==='yes'||second==='yes')return 'no'
  return first==='no'&&second==='no'?'yes':'unknown'
}
function quantify(results){
  return results.every(Boolean)?'yes':results.some(Boolean)?'unknown':'no'
}
function* ranges(max){
  for(let i=0;i<=max;i++)for(let j=i;j<=max;j++)yield [i,j]
}
test('A permitted value does not settle equality with the upper limit',()=>{
  const y=[4,4]
  for(const x of [[3,3],[4,4],[3,4]])assert.equal(greater(x,y),'no')
  assert.deepEqual([[3,3],[4,4],[3,4]].map(x=>equality(x,y)),['no','yes','unknown'])
})
test('1,296 pairs of integer ranges agree with all possible exact pairs',()=>{
  let count=0
  for(const x of ranges(7))for(const y of ranges(7)){
    const truth=[]
    for(let i=x[0];i<=x[1];i++)for(let j=y[0];j<=y[1];j++)truth.push(i===j)
    assert.equal(equality(x,y),quantify(truth))
    count++
  }
  assert.equal(count,1296)
})
test('1,770 ranges within positive, complete totals compare a part with the rest',()=>{
  let count=0
  for(let n=1;n<=20;n++)for(const [lo,hi]of ranges(n)){
    const truth=[]
    for(let part=lo;part<=hi;part++)truth.push(part*2>n)
    assert.equal(greater([lo,hi],[n-hi,n-lo]),quantify(truth))
    count++
  }
  assert.equal(count,1770)
})
test('Different populations or units never support a definite comparison',()=>{
  for(const change of [{populationId:'urn:population:2'},{unitId:'urn:unit:other'}]){
    assert.equal(greater([6,6],[3,3],false,change),'unknown')
  }
})
