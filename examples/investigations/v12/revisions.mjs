// Link two preserved, complete snapshots. Entry IDs are local to each snapshot.
// Neither an unchanged verdict nor a navigation link establishes renewed proof.
import {isDeepStrictEqual as same} from 'node:util';
import {commitment,reviewFindings} from './findings.mjs';
const require=(ok,why)=>{if(!ok)throw Error(why)};
const byKey=items=>new Map(items.map(x=>[x.key,x]));

export async function reviewRevision(previous,current,notes,expected){
  try{
    // Trust anchors come from the custodian. These functions never fetch or sign them.
    const [a,b,changes,pins]=structuredClone([previous,current,notes,expected]);
    require(commitment(a)===pins.previous,'Previous snapshot differs from the preserved record');
    const before=await reviewFindings(a,pins.before);
    const after=await reviewFindings(b,pins.after);
    if(before.status!=='accounted'||after.status!=='accounted')
      return {status:'review',reasons:[...before.reasons,...after.reasons]};
    require(a.manifest.investigationId===b.manifest.investigationId,'Unrelated investigation');
    const prior=a.manifest.events,now=b.manifest.events;
    require(now.length>prior.length&&same(prior,now.slice(0,prior.length)),'Preserve the complete earlier source history');
    const added=now.slice(prior.length);
    const withdrawn=new Set(added.flatMap(e=>e.withdraws??[]));
    require(withdrawn.size,'Identify a correction');
    require(Array.isArray(changes)&&byKey(changes).size===changes.length,'Duplicate reassessment');
    const notesByKey=byKey(changes);
    const results=byKey(after.findings);
    const reviewed=byKey(after.exclusions);
    const reassessed=[],unaffected=[];
    for(const old of before.findings){
      const {key}=old;
      const fresh=results.get(key);
      const lost=old.sources.filter(s=>withdrawn.has(s));
      const changed=!fresh||!same(old.sources,fresh.sources)||old.outcome!==fresh.outcome||
        old.gap!==fresh.gap||old.reopen!==fresh.reopen||!same(old.trail,fresh.trail);
      if(!lost.length&&!changed){
        unaffected.push(key);
        continue;
      }
      const note=notesByKey.get(key);
      require(note&&typeof note.reason==='string'&&note.reason.trim()&&note.prior===old.assessmentId,
        'Explain each changed or affected finding, including an unchanged answer');
      const exception=reviewed.get(key);
      // A previously automatic follow-up can disappear only if the parent is reassessed.
      const trigger=before.occurrences.find(x=>x.followUp===key);
      const closed=trigger&&after.occurrences.some(x=>x.key===trigger.key&&x.followUp!==key);
      require(fresh||exception||closed,'Previous question disappeared without a scoped basis');
      const disposition=fresh?'reassessed':exception?'excluded':'condition changed';
      require(note.current===(fresh?.assessmentId??null)&&note.disposition===disposition,'Incorrect replacement or disposition');
      reassessed.push({key,prior:old.assessmentId,current:note.current,disposition,reason:note.reason,
        before:old.outcome,after:fresh?.outcome??null,lost,retainedAnswer:old.outcome===fresh?.outcome});
      notesByKey.delete(key);
    }
    require(!notesByKey.size,'Unexpected reassessment');
    return {status:'linked',previous:pins.previous,current:commitment(b),notes:commitment(changes),
      reassessed,unaffected,withdrawn:[...withdrawn].sort(),reasons:[]};
  }catch(e){
    return {status:'review',reasons:[String(e.message)]};
  }
}
