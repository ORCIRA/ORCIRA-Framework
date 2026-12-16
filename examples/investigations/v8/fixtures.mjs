import {readFileSync} from 'node:fs';
import {fixtureProfile} from '../v6/fixtures.mjs';
import {prepareVisits} from '../v7/fixtures.mjs';
import {checkRoutes} from './routing.mjs';
export const {content,graph,pin,short,questions,edges,byName,pathTo,pre,build,check,exchange}=fixtureProfile(
  readFileSync(new URL('./shared/core.definition.json',import.meta.url),'utf8'),checkRoutes,
  preparePhysical);

export function preparePhysical(ctx){
  prepareVisits(ctx);
  for(const s of ctx.steps){
    // A return from observed use can reassess the original handoff with fresh material.
    if(s.q.endsWith(':custody')&&s.origin?.origin?.q===s.q&&s.origin.q.endsWith(':asset-use'))
      s.subjects.transferId=s.origin.origin.subjects.transferId;
  }
}
