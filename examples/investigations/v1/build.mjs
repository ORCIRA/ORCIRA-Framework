import {buildCases} from '../build-cases.mjs';
import {caseSources,cloudScenario,cloudPlan} from './sources.mjs';
import {scenarios} from './scenarios.mjs';
import {routing} from './routes.mjs';

await buildCases(new URL('./',import.meta.url),'1.4.0',
  [...scenarios,cloudScenario].map(scenario=>({
    scenario, plan:scenario===cloudScenario?cloudPlan:routing[scenario.id], ...caseSources(scenario),
  })));
