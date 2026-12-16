// Case 184. Synthetic examples independent of the locked questions and scores.
import test from 'node:test'
import assert from 'node:assert/strict'
import {verifyFacts} from '../../../v17/evidence.mjs'
import {exampleMeasure} from '../../../v11/measures.mjs'

const window={status:'bounded',start:'2026-03-04T08:00:00Z',end:'2026-03-04T08:01:00Z'}
const refs=['input','policy'].map(exhibitId=>({type:'EvidenceReference',metadata:{exhibitId}}))
const scope={subject:'urn:subject:worker',populationId:'urn:pool:x',unitId:'urn:unit:centicores',
  leftMetricId:'urn:measure:load',rightMetricId:'urn:measure:threshold'}
function compare(load,limit,edit={}){
  const facts=exampleMeasure('exceeds','yes',scope,window,refs)
  Object.assign(facts.left,{lower:load,upper:load})
  Object.assign(facts.right,{lower:limit,upper:limit},edit)
  return ['yes','no'].filter(v=>verifyFacts('exceeds',v,scope,window,facts,refs))
}

test('The same digits use different denominators until normalized',()=>{
  assert.deepEqual(compare(160,85,{denominator:2}),[])
  assert.deepEqual(compare(160,85,{unitId:'urn:unit:allocation-percentage'}),[])
  assert.deepEqual(compare(160,170),['no'])
  assert.deepEqual(compare(170,170),['no'])
  assert.deepEqual(compare(171,170),['yes'])
})

test('Every normalized comparison still permits opposite recorded decisions',()=>{
  let comparisons=0
  for(let capacity=1;capacity<=4;capacity++){
    for(const percent of [25,50,75,85,100]){
      for(let load=0;load<=100*capacity;load++){
        const input={capacity,percent,load}
        const expected=load>capacity*percent
        assert.deepEqual(compare(load,capacity*percent),[expected?'yes':'no'])
        const worlds=[true,false].map(output=>({input,output,disagreement:expected!==output}))
        assert.deepEqual(worlds[0].input,worlds[1].input)
        assert.notEqual(worlds[0].disagreement,worlds[1].disagreement)
        comparisons++
      }
    }
  }
  assert.equal(comparisons,5020)
})

test('A contrary recorded outcome alone leaves its cause open',()=>{
  const sameRecord={input:160,limit:170,output:true}
  const worlds=['different rule applied','different input used'].map(cause=>({evidence:sameRecord,cause}))
  assert.deepEqual(worlds[0].evidence,worlds[1].evidence)
  assert.notEqual(worlds[0].cause,worlds[1].cause)
})
