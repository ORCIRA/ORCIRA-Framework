import copy
import json
from pathlib import Path
import tempfile
import unittest

from blind import READERS, observation, packet
from engine import Desk, E, G, Q, load, rerun
from followup import route_card, compare_bindings, impact, challenge
from score import assess, analyze, trail, write
from validation import readings, validate


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.d = Desk(load(1),'graph')

    def test_release_gate(self):
        for source in ('U','J','F'):
            with self.assertRaises(ValueError):
                self.d.run(['ask','Q5',source,'0','test'])
        self.assertEqual(self.d.log, [])
        self.d.run(['ask','Q5','B','0','test'])
        self.assertIn('C', self.d.available())
        with self.assertRaises(ValueError):
            self.d.run(['ask','Q5','C','0','double request'])
        with self.assertRaises(ValueError):
            self.d.run(['record','y','C','-','future source'])
        with self.assertRaises(ValueError):
            self.d.run(['record','u','B','-','no reopen condition'])
        with self.assertRaises(ValueError):
            self.d.run(['record','n','B','1','future step'])
        self.d.run(['record','u','B','-','manifest only','obtain inbox journal'])
        with self.assertRaises(ValueError):
            self.d.run(['ask','Q6','C','r1','different question'])
        self.assertNotIn('C', self.d.exhibits)
        self.d.run(['checkpoint']+['u:1']*5)
        self.assertIn('J',self.d.available())
        with self.assertRaises(ValueError):
            self.d.run(['checkpoint']+['u:1']*5)

    def test_tampering(self):
        d = observation('L1')
        for what in ('drop','reorder','edit','response','arm'):
            events = copy.deepcopy(d.log)
            if what=='drop':
                del events[2:4]
            if what=='reorder':
                events[0],events[2] = events[2],events[0]
            if what=='edit':
                events[1]['command'][-1] += ' altered'
            if what=='response':
                events[0]['response']='0'*64
            with self.subTest(what=what), self.assertRaises(ValueError):
                rerun(d.case, 'catalog' if what=='arm' else 'graph', events)
        with self.assertRaises(ValueError):
            d.run(['final']+['u:1']*5)

    def test_review_redaction_and_phases(self):
        for lane, reader, d, r in readings():
            data = packet(d)
            self.assertEqual(set(data),{'alert','claims','before','after','criteria'})
            self.assertNotIn('U',data['before']['exhibits'])
            self.assertEqual({'A',*data['before']['exhibits'],*data['after']['exhibits']}, set(d.exhibits))
            self.assertNotIn(d.case['update'],json.dumps(data['before'],ensure_ascii=False))
            bad = copy.deepcopy(r)
            bad['before'][0]['via']=[d.steps[-1]['id']]
            with self.assertRaises(ValueError):
                validate(d,bad)


class AuditTests(unittest.TestCase):
    def test_reuse_and_stale_evidence(self):
        d = observation('L1')
        steps = d.steps
        self.assertEqual(trail(steps,[15]),{1,5,9,10,13,14,15})
        self.assertNotIn(8,trail(steps,[15]))
        result = assess(steps, d.answers['before'][4], d.case['key']['after'][4])
        self.assertEqual(result['stale'],[8,11,12])
        self.assertEqual(result['missing'],['J','U'])
        # Keeping a corrected final answer while still using withdrawn work must fail.
        broken = copy.deepcopy(steps)
        broken[-1]['uses']=[10,11]
        self.assertEqual(assess(broken, d.answers['after'][4], d.case['key']['after'][4])['stale'],[8,11])

    def test_navigation_is_not_proof(self):
        d = observation('L9')
        self.assertEqual(d.steps[7]['parent'],2)
        self.assertNotIn(2,trail(d.steps,[8]))
        self.assertEqual(impact(d.steps[:9], [2]),{2,4})

    def test_guidance(self):
        self.assertEqual(len(E),len(G['transitions']))
        for triple, edge in E.items():
            card = route_card(*triple)
            self.assertEqual(card['lead'],edge['metadata']['leadBasis'])
            self.assertEqual(card['guard'],edge['guardOutcome'])
            self.assertTrue(card['scope'] and card['activation'])
            keys = card['retained']
            left = {k:'abc' for k in keys}
            self.assertEqual(compare_bindings(card,left,left),dict(changed=[],missing=[]))
            for k in keys:
                self.assertIn(k,card['requirements'])
                self.assertIn(k,Q[card['source']]['parameters'])
                self.assertIn(k,Q[card['target']]['parameters'])
                self.assertEqual(compare_bindings(card,left,{**left,k:'zzz'})['changed'],[k])
                self.assertEqual(compare_bindings(card,left,{**left,k:''})['missing'],[k])
            if card['independent']:
                self.assertIn(card['independent'],card['requirements'])
        self.assertIn('Q8',route_card('Q1','y','Q150')['requirements'])

    def test_scenario_specific_binding_controls(self):
        for triple, key, a, b in [
            (('same-entity','n','distinct'),'identityRule','inbox','household'),
            (('stage','y','stage'),'revisionId','V8','any revision'),
            (('same-entity','n','relation'),'rightId','East','North'),
            (('relation','y','same-entity'),'leftId','lease','file write')]:
            card = route_card(*triple)
            self.assertIn(key,compare_bindings(card,{key:a},{key:b})['changed'])

    def test_all_runs(self):
        with tempfile.TemporaryDirectory() as root:
            summary = write(Path(root))
            self.assertEqual(summary['trials'], len(READERS))
            self.assertEqual(summary['graph']['visits'],66)
            self.assertEqual(summary['catalog']['visits'],53)
            self.assertEqual(summary['post_trial']['navigation_exact'],5)
            self.assertEqual(summary['post_trial']['evidence_exact'],10)
            self.assertEqual(summary['graph']['listed'],19)
            for arm in ('catalog','graph'):
                counts=summary[arm]
                self.assertEqual(counts['recovered'],10)
                self.assertEqual(counts['cited'],50)
                self.assertEqual(counts['stale'],0)
                self.assertEqual(counts['visits'],counts['leads']+counts['starts']+counts['revisits'])

    def test_remove_dependency(self):
        run = next(analyze(*item)[0] for item in readings() if item[0]=='L1')
        run['steps'][10]['uses']=[9]
        self.assertFalse(challenge([run])[0]['evidence_exact'])
