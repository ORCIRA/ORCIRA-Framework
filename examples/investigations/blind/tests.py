import unittest
from copy import deepcopy
from findings import known_dispositions, event_link
from revision import final_graph
from check_graph import verify
from reader_adapter import load, here, normalize


class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = final_graph()
        cls.questions = {q['metadata']['displayId']:q for q in cls.graph['questions']}

    def test_supported_absence_is_known(self):
        self.assertEqual(known_dispositions(['a','b'],{'a':'yes','b':'no'}),'yes')

    def test_gap_remains_open(self):
        original = {'a':'yes','b':'unknown'}
        self.assertEqual(known_dispositions(['a','b'],original),'no')
        self.assertEqual(original['b'],'unknown')
        self.assertEqual(known_dispositions(['a','c'],original),'no')

    def test_undetermined_scope(self):
        for items, snapshot in ((None,{}), ([],{}), (['a'],None)):
            self.assertEqual(known_dispositions(items,snapshot),'unknown')

    def test_reject_duplicates_and_other_status(self):
        with self.assertRaises(ValueError):
            known_dispositions(['x','x'],{'x':'yes'})
        with self.assertRaises(ValueError):
            known_dispositions(['x'],{'x':'not found'})

    def test_record_limit(self):
        for q in ['Q6','Q7','Q5','Q85','Q86']:
            self.assertFalse(event_link(self.questions[q]))
        for q in ['stage','commit','reconciled']:
            self.assertTrue(event_link(self.questions[q]))

    def test_independent_guards(self):
        expected = {('Q6','approval'):'yes',('service-effect','contribution'):'yes',
                    ('Q85','reconciled'):'yes',('Q86','reconciled'):'yes'}
        for a,b in [('received','inventory'),('commit','history'),('Q5','inventory'),('read','inventory'),('inventory','sufficiency'),
                    ('operator','sufficiency'),('sufficiency','handoff'),('contribution','handoff')]:
            expected[a,b] = 'yes no unknown'
        edges = set()
        for edge in self.graph['transitions'][-28:]:
            self.assertTrue(edge['metadata']['independent'])
            self.assertTrue(edge['metadata']['leadBasis'].strip())
            edges.add((edge['sourceQuestionId'].split(':')[-1],
                       edge['targetQuestionId'].split(':')[-1],edge['guardOutcome']))
        self.assertEqual(edges,{(s,t,g) for (s,t),guards in expected.items() for g in guards.split()})

    def test_forbid_dangling_or_duplicate_route(self):
        for duplicate in [False,True]:
            graph=deepcopy(self.graph)
            if duplicate:
                graph['transitions'].append(graph['transitions'][-1])
            else:
                graph['transitions'][-1]['targetQuestionId']='absent'
            with self.assertRaises(AssertionError):
                verify(graph)

    def test_reject_bad_inputs(self):
        p=load(here/'trial/packets.json')[0]
        original=load(here/'trial/east.json')[0]
        for field,value in [('refs',['Z999']), ('from',0), ('also',[999]), ('window',p['window'][::-1])]:
            c=deepcopy(original)
            c['steps'][1][field]=value
            with self.assertRaises(AssertionError):
                normalize('test',c,p)


if __name__ == '__main__':
    unittest.main()
