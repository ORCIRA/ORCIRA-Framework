import {test} from 'node:test'
import assert from 'node:assert/strict'
import {questionsDue,commitment} from '../../v12/findings.mjs'
import {content,digest} from '../../v12/validate.mjs'
import {relatedWindows} from './hints.mjs'

const q=JSON.parse(content).questions[0]
const bindings=Object.fromEntries(Object.keys(q.parameters).filter(k=>k!=='window').map(k=>[k,'urn:demo:'+k]))
const source=(id,withdraws=[])=>({kind:'source',id,withdraws,sha256:commitment(['simulation',id])})
function pair(){
  const events=['X','Y','Z'].map(id=>source(id))
  for(const [id,t,offset] of [['X','23','Z'],['Y','17','-06:00'],['Z','15','-08:00']]){
    const window={status:'bounded',start:'2024-02-29T'+t+':45:00'+offset,end:'2024-02-29T'+t+':55:00'+offset}
    const scope={bindings:structuredClone(bindings),window,eventId:'one'}
    events.push({kind:'question',id:'q'+id,sources:[id],reason:'Controlled comparison',questionId:q.id,scopes:{[q.id]:scope}})
  }
  return {pin:digest,investigationId:'urn:demo',events}
}

test('a suggestion never replaces the three original questions',()=>{
  const m=pair(),before=commitment(m)
  const groups=relatedWindows(m)
  assert.deepEqual(groups,[questionsDue(m).map(x=>x.key).sort()])
  assert.equal(groups[0].length,3)
  groups[0].length=0
  assert.equal(relatedWindows(m)[0].length,3)
  assert.equal(commitment(m),before)
})
test('a withdrawn trigger leaves the other two related',()=>{
  const m=pair()
  m.events.push(source('W',['X']))
  assert.deepEqual(relatedWindows(m),[questionsDue(m).filter(x=>x.triggerActive).map(x=>x.key).sort()])
  assert.equal(relatedWindows(m)[0].length,2)
})
test('exclude a reviewed exception and restore it when its support expires',()=>{
  const m=pair(),key=questionsDue(m)[0].key
  m.events.push(source('W'),{kind:'exception',id:'exception',reason:'Independently checked scope',sources:['W'],
    obligation:key,review:commitment('controlled')})
  assert.equal(relatedWindows(m)[0].length,2)
  assert(!relatedWindows(m)[0].includes(key))
  m.events.push(source('Z2',['W']))
  assert.equal(relatedWindows(m)[0].length,3)
})
test('different widths of fractional seconds stay separate',()=>{
  const m=pair()
  m.events[3].scopes[q.id].window.start='2024-02-29T23:45:00.000Z'
  m.events[4].scopes[q.id].window.start='2024-02-29T17:45:00.0-06:00'
  assert.deepEqual(relatedWindows(m),[])
})
test('do not group similar time windows from different events',()=>{
  const m=pair()
  for(let i=3;i<6;i++)m.events[i].scopes[q.id].eventId='event'+i
  assert.deepEqual(relatedWindows(m),[])
})
test('refuse unauthenticated graph selection and malformed times',()=>{
  const m=pair()
  assert.throws(()=>relatedWindows({...m,pin:commitment('arbitrary')}))
  m.events[3].scopes[q.id].window.end='2024-02-30T23:55:00Z'
  assert.throws(()=>relatedWindows(m))
})
test('time zone choice must preserve both endpoints',()=>{
  const m=pair()
  m.events[4].scopes[q.id].window.end='2024-02-29T17:55:00-07:00'
  assert.equal(relatedWindows(m)[0].length,2)
  m.events[5].scopes[q.id].window.start='2024-02-29T15:45:00-07:00'
  assert.deepEqual(relatedWindows(m),[])
})
