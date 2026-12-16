import {readFileSync} from 'node:fs';
import {fixtureProfile} from '../v6/fixtures.mjs';
import {preparePhysical} from '../v8/fixtures.mjs';
import {checkRoutes} from './routing.mjs';

function prepare(ctx){
  // Keep the same synthetic entities when a cycle returns via another domain.
  // The same system may be called a host, the same artifact a file version.
  const names={hostId:'systemId',artifactVersion:'fileVersion',itemId:'partId'};
  for(const step of ctx.steps){
    for(const key of Object.keys(step.subjects)){
      if(key!=='subject')step.subjects[key]=ctx.id('binding-'+(names[key]??key));
    }
  }
  preparePhysical(ctx);
  for(const step of ctx.steps){
    if(step.q.endsWith(':quantity')){
      step.subjects.totalId='urn:orcira:count:32';
      step.subjects.cutoffId='urn:orcira:asof:2026-01-01T00:08:00Z';
    }
    if(step.q.endsWith(':entity-count'))step.subjects.countClaim='urn:orcira:count:2';
    if(step.q.endsWith(':threshold'))step.subjects.thresholdId='urn:orcira:count:5';
    const m=step.edge?.metadata;
    if(m?.resourcePath)step.subjects.resourceId=step.origin.subjects.resourceId;
    for(const k of m?.retainBindings??[])step.subjects[k]=step.origin.subjects[k];
    for(const [l,r] of Object.entries(m?.bindingMap??{}))step.subjects[r]=step.origin.subjects[l];
  }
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
export const {content,graph,pin,short,questions,edges,byName,pathTo,pre,build:rawBuild,check,exchange}=fixtureProfile(
  readFileSync(new URL('./shared/core.definition.json',import.meta.url),'utf8'),checkRoutes,prepare);

// Supply independent, positive link assertions for structural fixtures only.
export function build(...args){
  const test=rawBuild(...args),{record,plan}=test;
  const index=new Map(record.entries.map(e=>[e.id,e]));
  for(const [id,v] of Object.entries(plan.visits)){
    const edge=byName.get(short(v.lead?.edge??'')),kind=edge?.metadata.leadTest;
    if(!kind)continue;
    const from=index.get(index.get(v.lead.from).targetInstanceId),to=index.get(id);
    const ref=x=>index.get(index.get(x.replace(/:v(\d+)$/,':o$1-0')).evidenceRefIds[0]);
    const a=ref(from.id),b=ref(id);
    const key='key-'+id,namespace='urn:orcira:test-scope';
    v.lead.premise={test:kind,key,namespace,basis:'Scoped synthetic records',source:a.id,target:b.id};
    for(const [e,x,role] of [[a,from,'source'],[b,to,'target']]){
      (e.metadata.pivots??=[]).push({test:kind,key,namespace,role,edge:edge.id,
        event:x.metadata.eventId,bindings:structuredClone(x.subjectBindings),window:structuredClone(x.timeContext),from:from.id,to:id});
    }
  }
  return test;
}
