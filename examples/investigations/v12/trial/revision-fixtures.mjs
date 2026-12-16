import {example,source} from './examples.mjs';
import {commitment} from '../findings.mjs';
export function pair(join){
  const d=example('yes',true);
  if(join)for(const c of [d.plan,d.record.metadata]){
    const [first,second]=c.conclusions;
    second.inputs.push({...first.inputs[0],role:'context'});
  }
  return d;
}
export function correct(d,ids){
  const fresh=structuredClone(d);
  const remap=new Map();
  const hashes=new Map();
  for(const id of ids){
    const old=d.manifest.events.find(e=>e.id===id);
    const e=source(id+'-new',[id]);
    fresh.manifest.events.push(e);
    remap.set(id,e.id);
    hashes.set(old.sha256,e.sha256);
  }
  // Build a new frozen fixture. The prior snapshot and manifest prefix are untouched.
  for(const key of ['plan','record'])
    fresh[key]=JSON.parse(JSON.stringify(fresh[key],(_,x)=>remap.get(x)??hashes.get(x)??x));
  return fresh;
}
export function note(f){
  return {key:f.key,prior:f.assessmentId,current:f.assessmentId,disposition:'reassessed',
    reason:'Rechecked the corrected roster against the same criterion and interval.'};
}
export const pins=(a,b)=>({previous:commitment(a),before:commitment(a.manifest),after:commitment(b.manifest)});
