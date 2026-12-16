"""Negative controls for math_audit.py. Supply the graph file and twenty-record directory."""
import argparse
import json
import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import math_audit as audit


class Qualification(unittest.TestCase):
    def setUp(self):
        self.base = json.loads((audit.BLIND / 'shared/core.definition.json').read_bytes())
        self.graph = json.loads(args.graph.read_bytes())
        self.meta = {q['metadata']['displayId']: q['metadata'] for q in self.graph['questions']}

    def reject(self, message):
        with self.assertRaisesRegex(ValueError, message):
            audit.index_graph(self.graph, self.base)

    def test_handoff_requires_inventory(self):
        self.meta['handoff']['resumePrerequisites'] = []
        self.reject('handoff: expected prerequisites')

    def test_circular_first_visit(self):
        self.meta['Q235']['resumePrerequisites'].append(audit.OWN)
        self.reject('Q235: expected prerequisites')

    def test_missing_validation(self):
        self.meta['Q235']['resumePrerequisites'].remove('validated-event')
        self.reject('Q235: expected prerequisites')

    def test_missing_visit_evidence(self):
        del self.meta['Q235']['assessmentEvidence']
        self.reject('Q235: missing visit-bound')

    def test_no_new_fresh_start(self):
        self.graph['entryQuestionIds'].insert(0, audit.PREFIX + 'Q315')
        self.reject('ordinary starts')

    def test_missing_outcome(self):
        self.graph['transitions'] = [e for e in self.graph['transitions']
                                     if not (e['sourceQuestionId'] == audit.PREFIX + 'Q1'
                                             and e['guardOutcome'] == 'no')]
        self.reject('Q1: missing no guard')

    def test_guard_deletion_despite_unchanged_adjacency(self):
        transitions = self.graph['transitions']
        for key in ['commit-no-history', 'received-unknown-inventory']:
            with self.subTest(guard=key):
                self.graph['transitions'] = [e for e in transitions if e['id'] != audit.PREFIX + key]
                self.reject(key)

    def test_branch_game(self):
        guards = {'start': {a: {'goal', 'loop'} for a in audit.ANSWERS},
                  'loop': {a: {'loop'} for a in audit.ANSWERS}, 'goal': {}}
        self.assertEqual(audit.game({'goal'}, guards, {'goal'}), {'goal': 0, 'start': 1})
        self.assertEqual(audit.game({'goal'}, guards, {'goal'}, arbitrary=True), {'goal': 0})
        guards['start']['unknown'] = {'loop'}
        self.assertEqual(audit.game({'goal'}, guards, {'goal'}), {'goal': 0})

    def test_record_damage(self):
        q, _, _, _, _, _, _, edges = audit.index_graph(self.graph, self.base)
        pin = sha256(args.graph.read_bytes()).hexdigest()
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for p in args.records.glob('*.record.json'):
                (folder / p.name).write_bytes(p.read_bytes())
            first = folder / '01.record.json'
            record = json.loads(first.read_bytes())
            selection = next(e['selections'][0] for e in record['entries'] if e.get('selections'))
            selection['transitionId'] = audit.PREFIX + 'commit-no-history'
            first.write_text(json.dumps(record), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'mismatched selected guard'):
                audit.observed(folder, self.graph, pin, edges, q)
            first.unlink()
            with self.assertRaisesRegex(ValueError, '01.record.json through 20.record.json'):
                audit.observed(folder, self.graph, pin, edges, q)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('graph', type=Path)
    parser.add_argument('records', type=Path)
    args = parser.parse_args()
    unittest.main(argv=[__file__])
