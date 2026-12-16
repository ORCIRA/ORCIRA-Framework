// A complete, local receiver for this candidate. It accepts no caller-supplied
// graph, remote imports, action permission or fallback to a weaker profile.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {validateBundle} from '../../../core/v0.1.0-draft.1/index.mjs';
import {checkComposition} from '../v2/composition.mjs';
import {checkEvidence} from './evidence.mjs';

const content=readFileSync(new URL('./shared/core.definition.json',import.meta.url),'utf8');
const digest='6c45301d40c8e19998b8bb4a45b6012e9aa5f17fed4ad63b48dcd328c7ebc89b';
if(createHash('sha256').update(content).digest('hex')!==digest)throw Error('draft.8.1 definition digest mismatch');
const graph=JSON.parse(content);
export async function validateInvestigation(record,plan){
  const fail=msg=>({status:'review',reasons:[msg]});
  try{
    const snapshot=structuredClone(record);
    const expected=structuredClone(plan);
    const bundle={format:'tensor-investigation-bundle',bindingVersion:graph.contractRef.bindingVersion,
      record:snapshot,definitions:[{path:'core.definition.json',content}]};
    if(snapshot.definitionReferences?.length!==1||snapshot.definitionReferences[0].sha256!==digest)
      return fail('Expected the pinned draft.8.1 definition');
    const exchange=await validateBundle(bundle);
    if(exchange.status!=='pass')return fail('Historical exchange did not validate');
    checkComposition(bundle);
    return checkEvidence(graph,snapshot,expected);
  }catch{
    return fail('Invalid investigation, layer composition or review plan');
  }
}
