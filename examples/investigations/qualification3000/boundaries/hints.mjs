// Development-only comparison over outputs from the pinned draft.12 receiver.
// Return pairs of keys for review. Do not issue answers or write back into the receiver.
import {questionsDue,commitment} from '../../v12/findings.mjs'
import {instant} from '../../v8/evidence.mjs'
function point(text) {
  const t=instant(text)
  if (!Number.isFinite(t)||text.endsWith('-00:00'))return null
  const digits=text.match(/\.(\d+)(?:Z|[+-])/)
  return [t,digits?digits[1].length:0]
}
export function relatedWindows(manifest) {
  const groups=new Map()
  for(const item of questionsDue(manifest)){
    if(!item.triggerActive||item.exception)continue
    const {window,...rest}=item.scope
    const start=point(window.start),end=point(window.end)
    if(!start||!end)continue
    const id=commitment({rest,start,end,precision:window.precision??null,status:window.status})
    if(!groups.has(id))groups.set(id,[])
    groups.get(id).push(item.key)
  }
  return [...groups.values()].filter(xs=>xs.length>1).map(xs=>xs.sort()).sort((a,b)=>a[0].localeCompare(b[0]))
}
