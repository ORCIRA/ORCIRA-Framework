import copy
import json
import tempfile
import unittest
from pathlib import Path

from blind import PAIRS, packet, read, validate
from engine import Q, E, case, Desk, replay, HERE
from dependencies import Evidence, closure
from score import write


def visit(i,refs,uses=(),parent=0,old=0):
    return dict(id=i,q='quantity',refs=list(refs),uses=list(uses),parent=parent,replaces=old)


class Proof(unittest.TestCase):
    def setUp(self):
        self.ev=Evidence()
        for k in 'BCD':
            self.ev.add(k,k)
        self.ev.record(visit(1,'B'))
        self.ev.record(visit(2,'C',parent=1))
        self.ev.record(visit(3,'D',[1,2]))
        self.ev.record(visit(4,'',[3]))

    def test_diamond(self):
        self.assertEqual(closure(self.ev.steps,[4]),{1,2,3,4})
        self.assertEqual(self.ev.correct('U','amended',['B']),[1,3,4])
        self.assertEqual(self.ev.report([2]),{2:['C']})
        with self.assertRaises(ValueError):
            self.ev.report([4])
        with self.assertRaises(ValueError):
            self.ev.record(visit(5,'C',[3]))
        with self.assertRaises(ValueError):
            self.ev.record(visit(5,'B'))
        self.ev.record(visit(5,'U',old=1))
        self.assertEqual(self.ev.live(),{2,5})
        self.ev.record(visit(6,'D',[2,5],old=3))
        self.assertEqual(self.ev.correct('V','second',['C']),[2,6])
        self.assertEqual(self.ev.live(),{5})

    def test_changing_a_live_finding(self):
        with self.assertRaises(ValueError):
            self.ev.record(visit(5,'C',[4],old=1))
        self.ev.record(visit(5,'C',old=1))
        self.assertEqual(self.ev.stale,{1,3,4})
        with self.assertRaises(ValueError):
            self.ev.record(visit(6,'D',old=1))

    def test_no_future_source(self):
        self.ev.correct('U','amended',['F'])
        with self.assertRaises(ValueError):
            self.ev.add('F','old')

    def test_no_leaks(self):
        d=Desk(case(1),'open')
        self.assertNotIn('Dispatch instruction',d.run(['status']))
        with self.assertRaises(ValueError):
            d.run(['ask','stage','B','look'])
        d.run(['plan','Which mailbox was used?'])
        with self.assertRaises(ValueError):
            d.run(['ask','stage','U','look'])
        d.run(['ask','stage','B','test'])
        with self.assertRaises(ValueError):
            d.run(['find','stage','u','B','-','0','test','why'])
        with self.assertRaises(ValueError):
            d.run(['find','stage','y','B','1','0','test','why'])

    def test_guidance(self):
        self.assertEqual((len(Q),len(E)),(532,1404))
        for m in E.values():
            for k in m.get('retainBindings',[]):
                self.assertIn(k,m['guidance'])
            for left,right in m.get('bindingMap',{}).items():
                self.assertIn(left,m['guidance'])
                self.assertIn(right,m['guidance'])
            if m.get('retainWindow'):
                self.assertIn('interval',m['guidance'])
        self.assertIn(('commit','y','difference'),E)
        self.assertNotIn(('effective','y','member'),E)

    def test_trial_replay(self):
        for i,pair in PAIRS.items():
            obj=packet(i)
            self.assertEqual(set(obj),{'alert','objectives','traces','criteria'})
            for lane in pair.values():
                d=read(lane)
                self.assertEqual(len(d.reports),3)
                for j,change in enumerate(d.c['corrections']):
                    before=d.reports[j]
                    steps=d.ledger.steps[:before['end']]
                    affected={s['id'] for s in steps if s['id'] not in before['stale'] and
                              any(set(steps[v-1]['refs']).intersection(change['withdraws']) for v in closure(steps,[s['id']]))}
                    self.assertEqual(affected,set(d.corrections[j]))
                    self.assertFalse(affected.intersection(d.reports[j+1]['ids']))

    def test_corruption(self):
        d=read('L01')
        for action in ('remove','move','edit','response','condition'):
            rows=copy.deepcopy(d.log)
            if action=='remove':rows.pop(1)
            if action=='move':rows[1],rows[2]=rows[2],rows[1]
            if action=='edit':rows[0]['command'][1]+='x'
            if action=='response':rows[-1]['reply']='000'
            with self.subTest(action=action),self.assertRaises(ValueError):
                replay(d.c,'guided' if action=='condition' else 'open',rows)

    def test_scoring(self):
        with tempfile.TemporaryDirectory() as name:
            results=write(Path(name))
            for arm in results.values():
                self.assertEqual(arm['attempts'],180)
                self.assertEqual(arm['withdrawals'],24)
                self.assertEqual(arm['correct']+arm['wrong'],arm['answered'])
                self.assertEqual(arm['direct']+arm['inferred'],arm['answered'])
                self.assertLessEqual(arm['recovered'],arm['changed'])


if __name__=='__main__':
    unittest.main()
