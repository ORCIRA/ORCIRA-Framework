// Independent arithmetic over the private submission files. Print aggregate checks only.
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'

const [root, results] = process.argv.slice(2)
const text = name => readFileSync(join(root,name),'utf8')
const input = name => JSON.parse(text(name))
const lines = name => text(name).split(/\r?\n/).map(x=>x.trim()).filter(Boolean)
const output = name => JSON.parse(readFileSync(join(results,name+'.json'),'utf8'))
const sum = values => values.reduce((s,v)=>s+Number(v),0)
const digest = v => createHash('sha256').update(JSON.stringify(v)).digest('hex')
const source=input('alert-lock.json')
const id = Object.fromEntries(Object.entries(source).map(([i,line])=>[line.split('|')[1],i]))
const cases = new Map()
const check = (a,b) => {if (a!==b) throw new Error('independent count mismatch')}
let exhibits=0,corrections=0
for(const author of 'ABCDEFGH'){
  let k
  for(const line of lines(author+'/cases.txt')){
    const [tag,...parts]=line.split('|').map(s=>s.trim())
    if(tag==='@'){
      k=id[parts[0]]
      check(line,source[k])
      assert(!cases.has(k))
      cases.set(k,[])
    }else if(tag==='?'){
      cases.get(k).push({phase:parts[0],keys:parts.slice(2)})
    }else if(['U','V'].includes(tag)){corrections++}
    else exhibits++
  }
}
const reader={},mapped={},plans={}
for(const role of 'PQYZ')for(let i=1;i<=4;i++){
  const folder=role+i+'/'
  if('PQ'.includes(role)){
    for(const line of lines(folder+'plans.txt')){
      const [k,...q]=line.split('|')
      ;(plans[k]??={})[role]=q[0].trim()==='-'?[]:q.map(t=>t.trim())
    }
    continue
  }
  for(const line of lines(folder+'opening.txt')){
    const [k,codes]=line.split(/\s+/)
    ;(reader[k]??={})[role]={codes,answers:[]}
  }
  let k
  for(const line of lines(folder+'review.txt')){
    if(line.startsWith('@')) k=line.split(/\s+/)[1]
    else reader[k][role].answers.push(line.split('|').slice(0,3).map(t=>t.trim()))
  }
}
for(const role of 'MN')for(let i=1;i<=2;i++){
  const lane=role+i
  for(const line of lines(lane+'/ratings.txt')){
    const [k,a,b,flag]=line.split('|').map(t=>t.trim())
    const [x,y]=digest([lane,k,'P'])<digest([lane,k,'Q'])?'PQ':'QP'
    ;(mapped[k]??={})[role]={[x]:a.split(',').map(Number),[y]:b.split(',').map(Number),flag}
  }
}
const counts=output('counts'), intake=output('intake')
const eligible=new Set(Object.keys(input('provisional.json')))
const flagged=Object.keys(input('held.json'))
check(eligible.size+flagged.length,cases.size)
check(Object.keys(plans).length,64)
check(sum(Object.values(plans).map(p=>p.P.length+p.Q.length)),702)
check(exhibits,intake.stats.exhibits)
check(corrections,intake.stats.corrections)
let verdict=0, backed=0, opportunities=0, agreement=0, complete=0
const bins={}
function add(name,items,k){
  const b=bins[name]??={issues:0,free:0,recognition:0,liberal:0,full_lists:0,full_recognition:0,both:0,either:0}
  b.issues+=items.length
  if(!items.length)return
  const sets=[]
  for(const planner of 'PQ'){
    const hits=new Set()
    for(const j of items){
      const l=mapped[k].M[planner][j],r=mapped[k].N[planner][j]
      assert(l<=plans[k][planner].length && r<=plans[k][planner].length)
      if(l||r)b.liberal++
      if(l&&l===r)hits.add(j)
    }
    sets.push(hits)
    b.free+=hits.size
    if(hits.size===items.length)b.full_lists++
  }
  b.both+=sets[0].intersection(sets[1]).size
  b.either+=sets[0].union(sets[1]).size
  for(const person of Object.values(reader[k])){
    const n=items.filter(j=>person.codes[j]==='a').length
    b.recognition+=n
    if(n===items.length)b.full_recognition++
  }
}
for(const [k,claims] of cases){
  const opening=[],later=[]
  let exact=true
  for(const [j,claim] of claims.entries()){
    ;(claim.phase==='a'?opening:later).push(j)
    for(let t=0;t<3;t++){
      const all=[claim.keys[t],reader[k].Y.answers[j][t],reader[k].Z.answers[j][t]]
      const choices=all.map(w=>w.slice(2).split(',').map(s=>s.split('').sort().join('')))
      const same=new Set(all.map(s=>s[0])).size===1
      const support=choices[0].some(s=>s!=='-'&&choices[1].includes(s)&&choices[2].includes(s))
      if(all[1][0]===all[2][0])agreement++
      if(same)verdict++
      if(same&&support)backed++
      else exact=false
      opportunities++
    }
  }
  if(exact)complete++
  add('author',opening,k)
  add('later',later,k)
  add(eligible.has(k)?'retained':'held',opening,k)
  add(Object.hasOwn(input('exception.json').delta,k)?'late_text':'stable_text',opening,k)
}
for(const [field,n] of Object.entries({opportunities,verdict,backed,strict_backed:complete})) check(n,intake.stats[field]??0)
for(const [name,vals] of Object.entries(bins)) for(const [k,v] of Object.entries(vals))check(v,counts.frames[name][k]??0)
check(agreement/opportunities,intake.verdict_readers.agreement)
console.log(JSON.stringify({cases:cases.size,opportunities,verdict,backed,agreement,complete,free:bins.author.free,recognition:bins.author.recognition,paired:bins.author.issues*2}))
