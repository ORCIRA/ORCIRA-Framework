// Scope control motivated by case 232. These states are examples, never new events.
import test from 'node:test'
import assert from 'node:assert/strict'
import {verifyFacts} from '../../../v17/evidence.mjs'

const stages=['send','receive','review']
const readings=['match','mismatch-A','mismatch-B']
const worlds=readings.flatMap(send=>readings.flatMap(receive=>
  readings.map(review=>({send,receive,review}))))
function verdict(observed,question){
  const possible=worlds.filter(w=>Object.entries(observed).every(([k,v])=>w[k]===v))
  assert.ok(possible.length)
  const answers=new Set(possible.map(question))
  return answers.size>1?'unknown':answers.has(true)?'yes':'no'
}
const discrepantAtSend=w=>w.send!=='match'
const changedInTransit=w=>w.send!==w.receive

test('A later discrepancy leaves the departure state open',()=>{
  const review='mismatch-A'
  assert.equal(verdict({review},discrepantAtSend),'unknown')
  // Same outcome for the transfer question with three different departure answers.
  for(const [observed,expected] of [[{review},'unknown'],[{review,send:'match'},'no'],
                                   [{review,send:'mismatch-B'},'yes']]){
    assert.equal(verdict(observed,changedInTransit),'unknown')
    assert.equal(verdict(observed,discrepantAtSend),expected)
  }
})

test('Check all partial observations of three stages against the information needed',()=>{
  let checked=0
  for(const w of worlds)for(let mask=0;mask<8;mask++){
    const observed=Object.fromEntries(stages.flatMap((s,i)=>mask&(1<<i)?[[s,w[s]]]:[]))
    const known=f=>f(w)?'yes':'no'
    assert.equal(verdict(observed,discrepantAtSend),mask&1?known(discrepantAtSend):'unknown')
    assert.equal(verdict(observed,changedInTransit),(mask&3)===3?known(changedInTransit):'unknown')
    checked++
  }
  assert.equal(checked,216)
})

test('The current statement verifier preserves a supplied stage binding',()=>{
  const at='2026-01-01T10:00:00Z'
  const window={status:'bounded',start:at,end:'2026-01-01T10:10:00Z'}
  const bindings={subject:'urn:batch:example',itemId:'urn:block:sample',revisionId:'urn:rev:one',
    contextId:'urn:stage:review',claimId:'urn:claim:discrepancy'}
  const facts={at,bindings,exhibitId:'sample',status:'explicit',region:'check',form:'text',reading:'mismatch'}
  const refs=[{metadata:{exhibitId:'sample',statement:facts}}]
  for(const stage of stages){
    const b={...bindings,contextId:'urn:stage:'+stage}
    assert.equal(verifyFacts('statement','yes',b,window,facts,refs),stage==='review')
  }
})
