// Case 167, synthetic counterexample. This is a limitation of the current evidence
// format, not an acceptance requirement for a future version.
import test from 'node:test'
import assert from 'node:assert/strict'
import {verifyFacts} from '../../../v17/evidence.mjs'

const window={status:'bounded',start:'2026-03-02T09:00:00Z',end:'2026-03-02T10:00:00Z'}
const bindings={subject:'urn:subject:staff',revisionId:'urn:view:1',itemId:'urn:item:page',
  claimId:'urn:claim:shown-as-approver',contextId:'urn:context:summary'}
const base={bindings,exhibitId:'map',at:window.start}
function accepts(answer,assertion){
  const facts={...base,...assertion}
  const ref={metadata:{exhibitId:'map',statement:structuredClone(facts)}}
  return verifyFacts('statement',answer,bindings,window,facts,[ref])
}
test('Two screen labels can produce the same field mapping record',()=>{
  const worlds=['Approved by','Prepared by'].map(label=>({
    label,trace:{field:'submitted_by',value:'Clerk 8'}}))
  assert.deepEqual(worlds[0].trace,worlds[1].trace)
  assert.deepEqual(worlds.map(x=>x.label==='Approved by'),[true,false])
  assert.equal(accepts('unknown',{status:'unresolved',gap:'Mapping omits the visible label',
    reopen:'Recover this view and revision with the label intact'}),true)
})
test('The existing format validates the reading structure, not its meaning',()=>{
  const mapping={region:'mapping log',form:'text',reading:'The value came from submitted_by.'}
  const allowed=[['yes','explicit'],['no','contrary']].filter(([answer,status])=>
    accepts(answer,{...mapping,status})).map(([answer])=>answer)
  // Characterization only. Both would require independent evidence review.
  assert.deepEqual(allowed,['yes','no'])
})
