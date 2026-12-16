// A complete, local receiver for this candidate. It accepts no caller-supplied
// graph, remote imports, action permission or fallback to a weaker profile.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {validateBundle} from '../../../core/v0.1.0-draft.1/index.mjs';
import {checkComposition} from '../v2/composition.mjs';
import {checkEvidence} from './evidence.mjs';

const bytes=readFileSync(new URL('./shared/core.definition.json',import.meta.url));
export const digest='dbbdaa52e583554fedb8cfcc1494d70642cd72973a947d588c3d222c4b83b835';
if(createHash('sha256').update(bytes).digest('hex')!==digest)throw Error('draft.13 definition digest mismatch');
// Navigation uses the same verified bytes and its own private graph.
export const content=bytes.toString('utf8');
const graph=JSON.parse(content);
export async function validateInvestigation(record,plan){
  const fail=msg=>({status:'review',reasons:[msg]});
  try{
    const snapshot=structuredClone(record);
    const expected=structuredClone(plan);
    const bundle={format:'tensor-investigation-bundle',bindingVersion:graph.contractRef.bindingVersion,
      record:snapshot,definitions:[{path:'core.definition.json',content}]};
    if(snapshot.definitionReferences?.length!==1||snapshot.definitionReferences[0].sha256!==digest)
      return fail('Expected the pinned draft.13 definition');
    const exchange=await validateBundle(bundle);
    if(exchange.status!=='pass')return fail('Historical exchange did not validate');
    checkComposition(bundle);
    return checkEvidence(graph,snapshot,expected);
  }catch{
    return fail('Invalid investigation, layer composition or review plan');
  }
}
