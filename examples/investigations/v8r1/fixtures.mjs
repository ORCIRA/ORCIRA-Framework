import {readFileSync} from 'node:fs';
import {fixtureProfile} from '../v6/fixtures.mjs';
import {preparePhysical} from '../v8/fixtures.mjs';
import {checkRoutes} from './routing.mjs';

function prepare(ctx){
  preparePhysical(ctx);
  for(const target of ctx.steps){
    if(!target.edge?.metadata.digitalAttribution)continue;
    const source=target.origin;
    const {operationId,systemId}=target.subjects;
    const scope={operationId,systemId,observedAt:'2026-01-01T00:08:00Z'};
    source.context.digitalOperation=scope;
    if(!source.q.endsWith(':commit')){
      const match=source.edge.metadata.requiresIndependentMatch?source.prior[0]:source.origin;
      match.context.digitalOperation={...scope};
    }
    target.selected.eventId=source.selected.eventId;
    target.prior.push(source);
  }
}
export const {content,graph,pin,short,questions,edges,byName,pathTo,pre,build,check,exchange}=fixtureProfile(
  readFileSync(new URL('./shared/core.definition.json',import.meta.url),'utf8'),checkRoutes,prepare);
