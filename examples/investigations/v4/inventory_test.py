"""Synthetic tests for bounded accounting. Run with python3 -B inventory_test.py."""
import unittest
from copy import deepcopy

from inventory import reconcile


def observation(identifier, member, outcome='yes', **changes):
    item = {'id': identifier, 'member': member, 'outcome': outcome,
            'origin': 'source-' + identifier, 'reference': 'receipt-' + identifier}
    return {**item, **changes}


class InventoryTest(unittest.TestCase):
    def test_case_16_read_population_and_copy_evidence_are_distinct(self):
        members = [f'B16/report-{i}/v1' for i in range(240)]
        records = [observation('first', members[0])]
        initial = reconcile(members, records, True)
        self.assertEqual(initial['counts'], {'yes': 1, 'no': 0, 'unknown': 239})
        self.assertEqual(initial['outcome'], 'unknown')
        self.assertEqual(initial['rows'][0]['references'], ['receipt-first'])
        self.assertTrue(all(row['limitations'] for row in initial['rows'][1:]))

        records.append(observation('late', members[1]))
        late = reconcile(members, records, True)
        self.assertEqual(late['counts'], {'yes': 2, 'no': 0, 'unknown': 238})
        records.append(observation('correction', members[1], 'no', supersedes='late'))
        untouched = deepcopy(records)
        corrected = reconcile(members, records, True)
        self.assertEqual(records, untouched)
        self.assertEqual(corrected['counts'], {'yes': 1, 'no': 1, 'unknown': 238})
        self.assertEqual(corrected['outcome'], 'unknown')
        for version in (late, corrected):
            changed = [i for i, row in enumerate(version['rows']) if row != initial['rows'][i]]
            self.assertEqual(changed, [1])
        row = corrected['rows'][1]
        self.assertEqual(row['references'], ['receipt-correction'])
        self.assertEqual(row['observations'][0], {**records[1], 'supersededBy': 'correction'})
        self.assertEqual(row['observations'][1], records[2])
        self.assertNotIn('supersededBy', late['rows'][1]['observations'][0])

    def test_accounting_can_be_complete_with_negative_findings(self):
        for kind in ('recipient', 'client', 'session', 'file-version', 'recovery-output'):
            with self.subTest(kind=kind):
                members = [kind + '/b', kind + '/a']
                records = [observation('1', members[1], 'no'), observation('2', members[0])]
                result = reconcile(members, records, True)
                self.assertEqual([r['member'] for r in result['rows']], members)
                self.assertEqual(result['counts'], {'yes': 1, 'no': 1, 'unknown': 0})
                self.assertEqual(result['outcome'], 'yes')
                self.assertEqual(reconcile(members, records, False)['outcome'], 'unknown')
        self.assertEqual(reconcile([], [], True)['outcome'], 'unknown')

    def test_inconclusive_observations_neither_exclude_nor_cancel(self):
        records = [observation('missing', 'm', 'unknown')]
        self.assertEqual(reconcile(['m'], records, True)['outcome'], 'unknown')
        records.append(observation('verified', 'm'))
        row = reconcile(['m'], records, True)['rows'][0]
        self.assertEqual(row['outcome'], 'yes')
        self.assertTrue(row['limitations'])
        records.append(observation('withdrawn', 'm', 'unknown', supersedes='verified'))
        self.assertEqual(reconcile(['m'], records, True)['outcome'], 'unknown')

    def test_no_majority_vote_or_silent_overwrite(self):
        records = [observation('1', 'm'), observation('2', 'm'), observation('3', 'm', 'no')]
        for complete in (True, False):
            result = reconcile(['m'], records, complete)
            self.assertEqual(result['outcome'], 'no')
            self.assertEqual(result['conflicts'], ['m'])
            self.assertEqual(result['counts'], {'yes': 0, 'no': 0, 'unknown': 1})
            self.assertEqual(result['rows'][0]['observations'], records)
        records.append(observation('4', 'm', supersedes='3'))
        self.assertEqual(reconcile(['m'], records, True)['outcome'], 'yes')

    def test_copies_and_transitive_links_cannot_inflate_source_count(self):
        records = [observation('a', 'm'), observation('b', 'm', origin='source-a'),
                   observation('c', 'm', reference='receipt-b'), observation('d', 'm')]
        row = reconcile(['m'], records, True)['rows'][0]
        self.assertEqual(row['source_groups'], [['a', 'b', 'c'], ['d']])
        self.assertEqual(row['references'], ['receipt-a', 'receipt-b', 'receipt-d'])
        records.append(observation('e', 'm', supersedes='b'))
        row = reconcile(['m'], records, True)['rows'][0]
        self.assertEqual(row['source_groups'], [['a', 'c'], ['d'], ['e']])
        records.append(observation('f', 'm', 'no', origin='source-a'))
        self.assertEqual(reconcile(['m'], records, True)['outcome'], 'no')

    def test_rejects_duplicate_unscoped_or_malformed_inputs(self):
        record = observation('1', 'a')
        for args in [
                ('a', [], True), (['a', 'a'], [], True), ([' '], [], True),
                (['a'], {}, True), (['a'], [], 1), ([], [record], True),
                (['a'], [record, record], True),
                (['a'], [record, {**record, 'id': 'alias'}], True),
                (['a'], [None], True), (['a'], [{}], True),
                (['a'], [{**record, 'outcome': 'maybe'}], True),
                (['a'], [{**record, 'origin': ''}], True),
                (['a'], [{**record, 'reference': []}], True),
                (['a'], [{**record, 'supersedes': None}], True),
                (['a'], [{**record, 'supersededBy': '2'}], True)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                reconcile(*args)

    def test_corrections_apply_to_one_active_prior_observation_only(self):
        first = observation('1', 'a')
        second = observation('2', 'a', 'no', supersedes='1')
        for records in ([second, first], [first, {**second, 'member': 'b'}],
                        [first, second, observation('3', 'a', supersedes='1')],
                        [first, {**second, 'supersedes': '2'}]):
            with self.subTest(records=records), self.assertRaises(ValueError):
                reconcile(['a', 'b'], records, True)


if __name__ == '__main__':
    unittest.main()
