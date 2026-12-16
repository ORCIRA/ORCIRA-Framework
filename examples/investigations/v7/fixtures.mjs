import {readFileSync} from 'node:fs';
import {fixtureProfile} from '../v6/fixtures.mjs';
import {checkRoutes} from './routing.mjs';

export const {content,graph,pin,short,questions,edges,byName,pathTo,pre,build,check,exchange}=fixtureProfile(
  readFileSync(new URL('./shared/core.definition.json',import.meta.url),'utf8'),checkRoutes,
  prepareVisits);

export function prepareVisits({steps,id}){
    for(const s of steps){
      for(const k of s.edge?.metadata.retainBindings??[])s.subjects[k]=s.origin.subjects[k];
      if(s.subjects.memberId)s.subjects.memberId=id('member-a');
      if(s.subjects.stageId)s.subjects.stageId=id('stage-'+s.n);
      if(s.subjects.transferId && s.q.endsWith(':custody'))s.subjects.transferId=id('handoff-'+s.n);
    }
}
