// Verify a scoped reading against the cited record. These checks cannot interpret
// natural language or establish the truth of the assertion inside the record.
import {isDeepStrictEqual as equal} from 'node:util';
import {instant,within} from '../v8/evidence.mjs';

const text=x=>typeof x==='string' && x.trim().length>0;
const only=(v,keys)=>v && typeof v==='object' && equal(Object.keys(v).sort(),[...keys].sort());
const scope=['subject','revisionId','itemId','claimId','contextId'];
const common=['bindings','at','exhibitId','status'];
export function checkStatement(answer,bindings,window,facts,refs){
  if(!only(bindings,scope)||!scope.every(k=>text(bindings[k])&&URL.canParse(bindings[k]))||
      !Array.isArray(refs)||refs.length===0||!facts||!text(facts.exhibitId)||
      !equal(facts.bindings,bindings)||!within(instant(facts.at),window))return false;
  const reference=refs.filter(r=>r?.metadata?.exhibitId===facts.exhibitId);
  if(reference.length!==1||!equal(reference[0].metadata.statement,facts))return false;
  if(answer==='unknown')return only(facts,[...common,'gap','reopen'])&&facts.status==='unresolved'&&
      text(facts.gap)&&text(facts.reopen)&&facts.gap!==facts.reopen;
  if(!text(facts.region))return false;
  if(facts.status==='absent')return answer==='no'&&only(facts,[...common,'region','complete'])&&facts.complete===true;
  if(!((facts.status==='explicit'&&answer==='yes')||(facts.status==='contrary'&&answer==='no')))return false;
  const keys=[...common,'region','form','reading'];
  if(!text(facts.reading))return false;
  if(facts.form==='text')return only(facts,keys);
  if(facts.form!=='symbol'||!only(facts,[...keys,'convention'])||
     !text(facts.convention)||facts.convention===facts.exhibitId)return false;
  const refsForMeaning=refs.filter(r=>r.metadata?.exhibitId===facts.convention);
  return refsForMeaning.length===1&&equal(refsForMeaning[0].metadata.interpretation,
    {contextId:bindings.contextId,claimId:bindings.claimId,at:facts.at,reading:facts.reading});
}
