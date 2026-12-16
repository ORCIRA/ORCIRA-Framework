// Experimental offline review profile 1. Use only after both snapshots validate.
// Local identifiers can recur after a reinterpretation of the same file.
import {commitment} from '../../v12/findings.mjs';

export function proofIndex(snapshot) {
  const entries=new Map(snapshot.record.entries.map(e=>[e.id,e]));
  const claims=new Map(snapshot.record.metadata.conclusions.map(c=>[c.claimId,c]));
  const plans=new Map(snapshot.plan.conclusions.map(c=>[c.claimId,c]));
  const hashes=new Map();
  const bind=id=>{
    if(hashes.has(id))return hashes.get(id);
    const entry=entries.get(id);
    if(!entry)throw Error('Absent proof input');
    // Keep evidence and interpretation, including attribution and time. Exclude
    // adjacent navigation decisions and unrelated branches of the investigation.
    let question=null;
    if(entry.type==='Assessment'){
      const visit=entries.get(entry.targetInstanceId);
      if(visit?.type!=='QuestionInstance')throw Error('Absent assessment scope');
      const fields=['id','definitionRef','questionId','subjectBindings','timeContext','metadata','parameterBindings'];
      question=Object.fromEntries(fields.filter(k=>Object.hasOwn(visit,k)).map(k=>[k,visit[k]]));
    }
    const hash=commitment([entry,question]);
    hashes.set(id,hash);
    return hash;
  };
  return finding=>{
    const {key,claimId,assessmentId,reason,trail}=finding;
    return commitment({key,assessmentId,reason,claim:claims.get(claimId),
      expected:plans.get(claimId),trail:trail.map(bind)});
  };
}
