// A complete, local receiver for this candidate. It accepts no caller-supplied
// graph, remote imports, action permission or fallback to a weaker profile.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {validateBundle} from '../../../core/v0.1.0-draft.1/index.mjs';
import {checkComposition} from '../v2/composition.mjs';
import {checkEvidence} from './evidence.mjs';

const content=readFileSync(new URL('./shared/core.definition.json',import.meta.url),'utf8');
const digest='880d30c6331d29f84dab08dd1e278c830d4170881f960a1d8d31f246c63cc0f7';
if(createHash('sha256').update(content).digest('hex')!==digest)throw Error('draft.10 definition digest mismatch');
const graph=JSON.parse(content);
export async function validateInvestigation(record,plan){
  const fail=msg=>({status:'review',reasons:[msg]});
  try{
    const snapshot=structuredClone(record);
    const expected=structuredClone(plan);
    const bundle={format:'tensor-investigation-bundle',bindingVersion:graph.contractRef.bindingVersion,
      record:snapshot,definitions:[{path:'core.definition.json',content}]};
    if(snapshot.definitionReferences?.length!==1||snapshot.definitionReferences[0].sha256!==digest)
      return fail('Expected the pinned draft.10 definition');
    const exchange=await validateBundle(bundle);
    if(exchange.status!=='pass')return fail('Historical exchange did not validate');
    checkComposition(bundle);
    return checkEvidence(graph,snapshot,expected);
  }catch{
    return fail('Invalid investigation, layer composition or review plan');
  }
}
