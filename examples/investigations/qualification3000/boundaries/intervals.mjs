import {questionsDue,commitment} from '../../v12/findings.mjs'
import {content,digest} from '../../v12/validate.mjs'
import {relatedWindows} from './hints.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const graph=JSON.parse(content)
const source=(id,withdraws=[])=>({kind:'source',id,withdraws,sha256:commitment(['clock fixture',id])})
const X=source('X'),Y=source('Y'),Z=source('Z',['X'])
const makeWindow=(start,end)=>({start,end,status:'bounded'})
const win=makeWindow('2024-02-29T23:45:00Z','2024-03-01T00:15:00Z')
const zones={
  zero:makeWindow('2024-02-29T23:45:00+00:00','2024-03-01T00:15:00+00:00'),
  previous:makeWindow('2024-02-29T17:45:00-06:00','2024-02-29T18:15:00-06:00'),
  half:makeWindow('2024-03-01T05:15:00+05:30','2024-03-01T05:45:00+05:30'),
  start:makeWindow('2024-02-29T17:45:01-06:00','2024-02-29T18:15:00-06:00'),
  finish:makeWindow('2024-02-29T17:45:00-06:00','2024-02-29T18:14:59-06:00'),
  precision:{...win,precision:'minute'},
  digits:makeWindow('2024-02-29T23:45:00.000Z','2024-03-01T00:15:00.000Z'),
  uncertain:makeWindow('2024-02-29T23:45:00-00:00','2024-03-01T00:15:00-00:00')
}
const counts={},checks=[],misses=[]
function count(name,ok){
  const c=counts[name]??={tested:0,passed:0}
  c.tested++
  if(ok)c.passed++
  else if(misses.length<12)misses.push(name)
}
const group={};let noBinding=0,oneBinding=0
for(const {id,parameters} of graph.questions){
  const fields=Object.keys(parameters).filter(x=>x!=='window')
  const bindings=Object.fromEntries(fields.map(k=>[k,'urn:fixture:'+k]))
  const base={eventId:'urn:example:event',bindings,window:win}
  const claim=(tag,scope)=>({id:tag,kind:'question',questionId:id,sources:[tag==='A'?'X':'Y'],
    reason:'Synthetic independent evidence line '+tag,scopes:{[id]:scope}})
  const left=claim('A',base)
  const variants={repeat:base,shuffle:{...base,bindings:Object.fromEntries(Object.entries(bindings).reverse())},
    event:{...base,eventId:'urn:another:example'}}
  if(fields.length)variants.subject={...base,bindings:{...bindings,[fields[0]]:'urn:another:subject'}}
  else noBinding++
  if(fields.length===1)oneBinding++
  for(const [kind,window] of Object.entries(zones))variants[kind]={...base,window}
  for(const [kind,v] of Object.entries(variants)){
    const right=claim('B',v)
    const m={pin:digest,investigationId:'urn:test:ordered',events:[X,Y,left,right]}
    const swapped={...m,events:[X,Y,right,left]},lost={...m,events:[...m.events,Z]}
    const raw=JSON.stringify(m)
    const due=questionsDue(m),rev=questionsDue(swapped)
    const keys=due.map(x=>x.key).sort(),hints=relatedWindows(m)
    const g=group[kind]??={examples:0,two:0,hinted:0}
    g.examples++;g.two+=+(due.length===2);g.hinted+=+(hints.length===1)
    count('source history immutable',JSON.stringify(m)===raw)
    count('two origins preserved',due.flatMap(d=>d.origins.map(x=>x.id)).sort().join('')==='AB')
    count('order invariant identity',keys.join(',')===rev.map(x=>x.key).sort().join(','))
    count('order invariant suggestions',JSON.stringify(hints)===JSON.stringify(relatedWindows(swapped)))
    count('no withdrawn suggestions',relatedWindows(lost).length===0)
    count('two keys on hint',hints.length===0||(keys.length===2&&JSON.stringify([keys])===JSON.stringify(hints)))
    checks.push([id,kind,due.length,hints.length])
  }
}
const result={digest,questions:graph.questions.length,noBinding,oneBinding,win,zones,group,counts,misses,
  checks:checks.length,trace:createHash('sha256').update(JSON.stringify(checks)).digest('hex')}
if(process.argv[2]==='check'){
  assert.deepEqual(result,JSON.parse(readFileSync(new URL('./data/intervals.json',import.meta.url))))
  console.log('window checks',result.checks,'misses',misses.length)
}else console.log(JSON.stringify(result,null,2))
assert.equal(misses.length,0)
