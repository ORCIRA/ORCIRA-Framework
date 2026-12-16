/* Standalone arithmetic from individual private ballots and plans. No investigator keys exported. */
import { readFileSync as file } from 'node:fs'
import { join } from 'node:path'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'
const [root, data, mode] = process.argv.slice(2)
const get = (...items) => file(join(...items),'utf8')
const raw = f => JSON.parse(get(root,f+'.json'))
const list = (d,f) => get(root,d,f+'.txt').split(/\r?\n/).map(t=>t.trim()).filter(Boolean)
const split = t => t.split('|').map(x=>x.trim())
const scope = raw('scope-final'), start=raw('scope-base'), alerts=raw('alert-lock')
const tag = Object.fromEntries(Object.entries(alerts).map(([id,row])=>[split(row)[1],id]))
const numbers = {}, evidence={}, origin={}, questionIndex={}, readers={}, byCase={}, author={}
const add = (obj,k,num=1) => obj[k]=(obj[k]??0)+Number(num)
const put = (obj,k,v) => {assert(!Object.hasOwn(obj,k));obj[k]=v}
for (const panel of 'PQW'){
  const seen={}
  for (let i=1;i<=5;i++) for(const line of list(panel+i,'plans')){
    const [k,...q]=split(line)
    put(seen,k,q[0]==='-'?0:q.length)
    if(panel!=='W')assert(Array.isArray(raw('plans-PQ')[panel][k]))
    add(numbers,panel,panel==='W'?seen[k]:raw('plans-PQ')[panel][k].length)
  }
  assert.equal(Object.keys(seen).length,100)
}
for (const panel of 'MN'){
  const rows={}
  for(let i=1;i<=3;i++) for(const line of list(panel+i,'match')){
    const [k,s,l,g,h]=split(line)
    const p=s.split(',').map(Number),q=l.split(',').map(Number)
    const digest=j=>createHash('sha256').update(JSON.stringify(['09-mapping',panel+i,k,j])).digest('hex')
    const positions=p.map((_,i)=>i).sort((a,b)=>digest(a).localeCompare(digest(b)))
    const unmask=x=>positions.map((_,idx)=>x[positions.indexOf(idx)])
    put(rows,k,{votes:unmask(p),later:unmask(q),gap:Number(g),extra:Number(h)})
  }
  assert.equal(Object.keys(rows).length,100)
  for(const [k,row] of Object.entries(rows)) (questionIndex[k]??=[]).push(row)
}
const additions={},discovery={}
for(let i=1;i<=5;i++)for(const row of list('W'+i,'additions')){
  const [k,...qs]=split(row)
  put(additions,k,qs[0]==='-'?0:qs.length)
}
for(const [k,{issues,review}] of Object.entries(scope)){
  const [a,b]=questionIndex[k], size=issues.length
  assert.equal(a.votes.length,b.votes.length);assert(a.votes.length>=size)
  const n=a.votes.length
  let openCount=0,late=0,missed=0,pre=0
  for(let j=0;j<n;j++){
    const p=a.votes[j]===b.votes[j]&&a.votes[j]>0, q=a.later[j]===b.later[j]&&a.later[j]>0
    if(j<size){if(p)openCount++;else if(q)add(discovery,'recovered')}
    else if(p){pre++;add(discovery,'anticipated')}
    else if(q){late++;add(discovery,'discovered')}
    if(!p&&!q)missed++
    add(discovery,'repeated',p&&q)
  }
  add(discovery,'none',size===n);add(discovery,'multi',n-size>1)
  add(discovery,'active_none',size===n&&additions[k]>0)
  add(discovery,'additions',additions[k]);add(discovery,'opened',openCount)
  add(discovery,'covered_late',pre+late);add(discovery,'full_late',n>size&&n-size===late)
  add(discovery,'complete',missed===0);add(discovery,'late',n-size)
  add(discovery,'required',n)
  const sets=start[k].votes.map(x=>new Set(x.flatMap(v=>v.split('+')).map(Number)))
  let score=0
  for(let j=0;j<size;j++){
    const u=a.votes[j],v=b.votes[j],strict=u===v&&u>0,lax=u>0||v>0
    const type=j>=start[k].claims.length?'challenger':['editor','one','both'][sets.filter(s=>s.has(j+1)).length]
    const cat=(origin[type]??={})
    add(cat,'count');add(cat,'matched',strict);add(cat,'liberal',lax)
    add(numbers,'questions');add(numbers,'matched',strict);add(numbers,'liberal',lax)
    add(numbers,'different_index',u>0&&v>0&&u!==v)
    add(numbers,'both_map',u>0&&v>0)
    if(strict)score++
  }
  byCase[k]={low:2*score<size,flagged:!!(a.gap||b.gap),block:review.status==='hold'||!!(a.extra||b.extra)}
  add(numbers,'complete',score===size);add(numbers,'flagged',byCase[k].flagged)
  add(numbers,'low',byCase[k].low)
}
const item = cell => {
  const [v,c]=cell.split(':')
  return {v,sets:c==='-'?[]:c.split(',').map(q=>[...q].sort().join(''))}
}
for(const lane of 'ABCDEFGHIJ'){
  let k
  for (const row of list(lane,'cases')){
    const [t,id,...values]=split(row)
    if(t==='@'){k=tag[id];put(author,k,[]);continue}
    if(t==='?'){
      const keys=values.slice(-3).map(item)
      author[k].push({when:id==='e'?'e':'a',keys})
      continue
    }
    add(evidence,t==='U'||t==='V'?'updates':'records')
  }
}
for(const panel of 'YZ'){
  const group={}
  for(let i=1;i<=5;i++){
    const lane=panel+i
    for(const row of list(lane,'opening')){
      const [k,opening]=row.split(/\s+/)
      put(group,k,{opening,lane,questions:[]})
    }
    let k
    for(const row of list(lane,'review')){
      if(row.startsWith('@')){k=row.split(/\s+/)[1];continue}
      const cells=split(row)
      group[k].questions.push({keys:cells.slice(0,3).map(item),flag:cells[3]==='flag'})
    }
  }
  assert.deepEqual(Object.keys(group).sort(),Object.keys(author).sort())
  for(const [k,row] of Object.entries(group)){
    const digest=j=>createHash('sha256').update(JSON.stringify(['06-position',row.lane,k,j])).digest('hex')
    const order=row.questions.map((_,j)=>j).sort((a,b)=>digest(a).localeCompare(digest(b)))
    const indices=row.questions.map((_,j)=>order.indexOf(j))
    const canonical={opening:indices.map(i=>row.opening[i]).join(''),questions:indices.map(i=>row.questions[i])}
    ;(readers[k]??=[]).push(canonical)
  }
}
const timing={},signals={}
for(const g of 'UV')for(let i=1;i<=2;i++)for(const s of list(g+i,'trigger')){
  const [id,decision,indicators]=split(s)
  ;(signals[id]??=[]).push({decision,indicators})
}
for(const [k,questions] of Object.entries(author)){
  add(evidence,'packets')
  const [a,b]=readers[k]
  let full=true,all=true,open=true
  for(const r of [a,b]) assert.equal(r.questions.length,questions.length)
  for(const [j,q] of questions.entries()){
    add(evidence,'objectives')
    for(const r of [a,b]) add(timing,q.when+r.opening[j])
    if(q.when==='e'){
      const rows=signals[k+'.'+(j+1)]
      assert.equal(rows.length,2)
      const same=rows.every(v=>v.decision==='new')
      add(timing,'both_new',same)
      add(timing,'agreed_trigger',same&&[...rows[0].indicators].some(x=>rows[1].indicators.includes(x)))
    }
    const same=q.when===a.opening[j]&&q.when===b.opening[j]
    if(!same)open=false
    add(evidence,'opening',same)
    if(q.when==='a'){
      add(evidence,'opening_count')
      for(const r of [a,b])add(numbers,'recognized',r.opening[j]==='a')
    }
    let disputed=a.questions[j].flag||b.questions[j].flag
    add(evidence,'flags',disputed)
    for(let t=0;t<3;t++){
      const [p,x,y]=[q,a.questions[j],b.questions[j]].map(z=>z.keys[t])
      const verdict=p.v===x.v&&p.v===y.v
      const support=verdict&&p.sets.some(s=>x.sets.includes(s)&&y.sets.includes(s))
      add(evidence,'opportunities');add(evidence,'verdict',verdict);add(evidence,'backed',support)
      add(evidence,'state'+t+'_backed',support)
      if(!verdict)full=false
      if(!support){all=false;disputed=true}
    }
    add(evidence,'review_evidence',disputed)
  }
  add(evidence,'complete_verdict',full);add(evidence,'complete_support',all);add(evidence,'complete_opening',open)
}
const counts=JSON.parse(get(data,'counts.json')).frames.all, summary=JSON.parse(get(data,'summary.json'))
const held=raw('held'), passed=raw('provisional'), opened=raw('reopen')
const retention={accepted:0,low_accepted:0,held:0}
for(const [k,r] of Object.entries(byCase)){
  assert(Object.hasOwn(held,k)!==Object.hasOwn(passed,k))
  if(Object.hasOwn(held,k)){retention.held++;continue}
  assert(!r.flagged&&!r.block&&Object.hasOwn(author,k))
  assert(signals[k].every(v=>v.decision==='clear'))
  retention.accepted++
  if(r.low)retention.low_accepted++
}
const extra=raw('supplements'),drafts=raw('drafts'),extended=raw('scope-extended')
const late={author:0,reviewer:0}
for(const [k,p] of Object.entries(extended)){
  assert.deepEqual(p.items,[...scope[k].issues.map(x=>['a',x]),...drafts[k].add.map(x=>['e',x]),
                            ...extra[k].extra.map(x=>['e',x.text])])
  late.author+=drafts[k].add.length
  late.reviewer+=extra[k].extra.length
  if(extra[k].status==='hold')assert(held[k].includes('supplement_hold'))
  assert.deepEqual(p.items.map(x=>x[0]),author[k].map(q=>q.when))
}
for(const [k,v] of Object.entries(late))assert.equal(v,summary.scope_extension.late[k]?.issues??0)
const remaining=500-JSON.parse(get(data,'../../continuity/data/carry.json')).reserve.n+opened.length-retention.accepted
assert.equal(remaining,summary.status.remaining)
assert.deepEqual(origin,summary.origins)
assert.equal(numbers.W,summary.preparation.measurement)
assert.equal(numbers.P+numbers.Q,summary.preparation.input)
for (const [k,v] of Object.entries({...numbers,...retention})) if(!['P','Q','W'].includes(k)) assert.equal(v,counts[k]??0,k)
for (const [k,v] of Object.entries(evidence))assert.equal(v,summary.proof[k]??0,k)
const clock=JSON.parse(get(data,'timing.json')).counts.all
for (const [k,v] of Object.entries(timing))assert.equal(v,clock[k]??0,k)
const measures=JSON.parse(get(data,'discovery.json')).frames.all
for(const [k,v] of Object.entries(discovery))assert.equal(v,measures[k]??0,k)
const result={numbers,evidence,origin,retention,remaining,timing,discovery,late}
if(mode==='check'){
  assert.deepEqual(result,JSON.parse(get(data,'recount.json')))
  console.log('independent count verified')
}else console.log(JSON.stringify(result,null,2))
