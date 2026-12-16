// A scoped exhibit must connect a lead before its answer can be assessed.
// Compare the observations to the separately supplied review specification.
import {isDeepStrictEqual as equal} from 'node:util';
const text=s=>typeof s==='string' && !!s.trim();
export function leadPremise(edge,from,to,sourceRef,targetRef,expected){
  const kind=edge.metadata.leadTest;
  if(!kind)return true;
  if(!expected||expected.test!==kind||!text(expected.key)||!text(expected.namespace)||
     !text(expected.basis)||expected.key===expected.namespace||
     expected.source!==sourceRef.id||expected.target!==targetRef.id||
     sourceRef.id===targetRef.id||sourceRef.metadata.materialId===targetRef.metadata.materialId)return false;
  const fact=(v,role)=>({test:kind,key:expected.key,namespace:expected.namespace,role,
    edge:edge.id,event:v.metadata.eventId,bindings:v.subjectBindings,window:v.timeContext,
    from:from.id,to:to.id});
  return [sourceRef,targetRef].every((ref,i)=>{
    const items=ref.metadata.pivots?.filter(x=>x.from===from.id&&x.to===to.id);
    return items?.length===1&&equal(items[0],fact(i?to:from,i?'target':'source'));
  });
}
export function checkPremises(graph,record,plan){
  const edges=new Map(graph.transitions.map(e=>[e.id,e]));
  const index=new Map(record.entries.map(x=>[x.id,x]));
  const inactive=new Set(record.entries.map(x=>x.supersedes?.entryId));
  const get=k=>inactive.has(k)?undefined:index.get(k);
  const selected=new Map(record.entries.filter(e=>e.type==='Decision'&&!inactive.has(e.id))
    .map(e=>[e.targetInstanceId,get(e.selectedAssessmentId)]));
  function directlyCited(a,k){
    const role={yes:'supports',no:'contradicts',unknown:'context'}[a?.outcome];
    return get(k)?.type==='EvidenceReference' && a?.inputs.some(i=>{
      const o=get(i.entryId);
      return i.role===role&&o?.type==='Observation'&&o.metadata.examinedFor===a.targetInstanceId&&o.evidenceRefIds.includes(k);
    });
  }
  for(const to of record.entries){
    if(to.type!=='QuestionInstance'||to.origin.kind!=='transition'||inactive.has(to.id))continue;
    const lead=plan.visits[to.id].lead;
    const edge=edges.get(lead.edge);
    if(!edge?.metadata.leadTest)continue;
    const w=lead.premise,a=get(lead.from),b=selected.get(to.id);
    if(!w||!directlyCited(a,w.source)||!directlyCited(b,w.target)||
       !leadPremise(edge,get(a.targetInstanceId),to,get(w.source),get(w.target),w))
      return {status:'review',reasons:['Unverified lead premise on '+edge.id]};
  }
  return {status:'pass',reasons:[]};
}
