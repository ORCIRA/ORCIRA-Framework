// Case 209. Synthetic records only. The frozen candidate is never altered here.
import test from 'node:test'
import assert from 'node:assert/strict'
import {verifyFacts} from '../../../v17/evidence.mjs'

const bindings={subject:'urn:subject:catalogue',revisionId:'urn:rev:4',itemId:'urn:list:1',
  contextId:'urn:context:sealed-list',claimId:'urn:claim:index-entry'}
const window={status:'bounded',start:'2026-05-02T08:00:00Z',end:'2026-05-02T08:10:00Z'}
const absence={bindings,at:window.start,exhibitId:'list',status:'absent',region:'entire index',complete:true}

test('Scope and coverage of the list are checked by the existing statement verifier',()=>{
  function check(b,facts){
    const refs=[{metadata:{exhibitId:'list',statement:structuredClone(facts)}}]
    return verifyFacts('statement','no',b,window,facts,refs)
  }
  assert.equal(check(bindings,absence),true)
  assert.equal(check(bindings,{...absence,complete:false}),false)
  for(const key of Object.keys(bindings)){
    assert.equal(check({...bindings,[key]:'urn:different:item'},absence),false)
  }
})

test('Searching every row in a list leaves the contents of a separate object open',()=>{
  const one={rows:['t1','t2'],contents:['t1','t2']}
  const two={rows:['t1','t2'],contents:['t1','t2','t3']}
  assert.deepEqual(one.rows,two.rows)
  assert.equal(one.rows.includes('t3'),false)
  assert.notEqual(one.contents.includes('t3'),two.contents.includes('t3'))
})

test('Coverage in one direction and accuracy in the other have different consequences',()=>{
  // An independent coverage or accuracy observation would be needed in a real case.
  const counts={tested:0,missing:0,extra:0,missingDespiteAccurateEntries:0,extraDespiteCompleteCoverage:0}
  for(let list=0;list<16;list++)for(let object=0;object<16;object++)for(let t=1;t<=8;t*=2){
    const listed=Boolean(list&t),present=Boolean(object&t)
    const coversObject=(object&~list)===0,entriesAccurate=(list&~object)===0
    counts.tested++
    if(!listed&&present){
      counts.missing++
      if(entriesAccurate)counts.missingDespiteAccurateEntries++
    }
    if(listed&&!present){
      counts.extra++
      if(coversObject)counts.extraDespiteCompleteCoverage++
    }
    if(coversObject&&!listed)assert.equal(present,false)
    if(entriesAccurate&&listed)assert.equal(present,true)
  }
  assert.deepEqual(counts,{tested:1024,missing:256,extra:256,missingDespiteAccurateEntries:108,extraDespiteCompleteCoverage:108})
})
