// Resolve observed aliases within one entity kind, namespace and identity rule.
// Two assertions from a single authoritative registry may be sufficient.
import {isDeepStrictEqual as equal} from 'node:util';
import {instant,within} from '../v8/evidence.mjs';
const id=v=>typeof v==='string'&&v.length>0&&v.trim()===v;
export function checkIdentity(answer,b,window,facts,refs){
  if(!equal(Object.keys(b).sort(),['entityKind','identityRule','leftId','rightId','subject'])||
     !Object.values(b).every(id)||b.leftId===b.rightId||!refs.length)return false;
  const exhibits=refs.map(r=>r.metadata.exhibitId);
  if(!exhibits.every(id)||new Set(exhibits).size!==refs.length)return false;
  if(answer==='unknown')return equal(facts,{status:'unresolved'});
  if(!['yes','no'].includes(answer)||!facts||!equal(Object.keys(facts).sort(),['left','right']))return false;
  const {left,right}=facts;
  for(const [row,obs] of [[left,b.leftId],[right,b.rightId]]){
    if(!row||!id(row.namespace)||!id(row.canonicalId)||!within(instant(row.observedAt),window)||
       !equal(row,{observationId:obs,subject:b.subject,entityKind:b.entityKind,identityRule:b.identityRule,
        authoritative:true,namespace:row.namespace,canonicalId:row.canonicalId,observedAt:row.observedAt,exhibitId:row.exhibitId}))return false;
  }
  return left.namespace===right.namespace&&equal(new Set(exhibits),new Set([left.exhibitId,right.exhibitId]))&&
    (left.canonicalId===right.canonicalId)===(answer==='yes');
}
