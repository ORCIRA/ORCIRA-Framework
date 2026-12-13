"""Counterexamples for explicit event contexts; no original-generator fixtures."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from event_profiles import (load_package,answer_profile,evaluate_route,definition_id,expand_scenarios)


class InvestigationHandoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph,cls.criteria,cls.catalog=load_package()
        cls.scenarios=expand_scenarios(json.loads((ROOT/'drafts/core/event-profiles/scenarios.json').read_text()))
        cls.positive={c['eventProfile']:c for c in cls.scenarios if c['id'].endswith('-supported')}

    def test_identity_leads_require_independent_mailbox_and_cloud_assessments(self):
        from evaluate_entry_scenarios import expand_suite, evaluate_case
        suite = expand_suite(json.loads((ROOT/'drafts/core/scenarios/entry-evidence-cases.json').read_text()))
        source = next(c for c in suite['cases'] if c['id'] == 'identity-supported-record')
        first = evaluate_case(self.graph, self.criteria, source)['trace'][0]
        self.assertEqual(('Q1', 'yes'), (first['nodeId'], first['answer']))
        for destination, profile in [('Q5', 'email-mailbox-rule'), ('Q4', 'cloud-data-access')]:
            edge = next(e for e in self.graph['edges'] if e['source'] == first['nodeId']
                        and e['decision'] == first['answer'] and e['target'] == destination)
            self.assertEqual('independent', edge['extensions']['tensor:routeContext']['targetAssessment'])
            seed = self.positive[profile]
            for variation, expected in [('supported', 'yes'), ('missing', 'unknown'),
                                        ('conflict', 'unknown'), ('different-object', 'no')]:
                with self.subTest(profile=profile, variation=variation):
                    target = deepcopy(seed)
                    if variation == 'missing':
                        target.pop('primary')
                    elif variation == 'conflict':
                        target['materialConflict'] = True
                    elif variation == 'different-object':
                        target['bindings']['operationId'] = 'a-different-operation'
                    result = evaluate_route(self.graph, self.criteria, self.catalog, target)['trace'][0]
                    self.assertEqual(definition_id(profile, destination), result['questionId'])
                    self.assertEqual(expected, result['answer'])
                    self.assertEqual('yes', first['answer'])
