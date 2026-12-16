import unittest
import scorecard as s


class Qualification(unittest.TestCase):
    def test_risk(self):
        for risk,n in ((.05,59),(.01,299),(.001,2995)):
            self.assertEqual(s.minimum_trials(risk),n)
            self.assertLessEqual(s.zero_limit(n),risk)
            self.assertGreater(s.zero_limit(n-1),risk)
        with self.assertRaises(ValueError):
            s.zero_limit(0)

    def test_no_denominator(self):
        self.assertIsNone(s.fraction(0,0))
        self.assertIsNone(s.kappa([])['kappa'])
        self.assertIsNone(s.kappa([('y','y')])['kappa'])

    def test_kappa(self):
        self.assertEqual(s.kappa([('y','n'),('n','y')])['kappa'],-1)
        self.assertEqual(s.kappa([('y','y'),('n','n')])['kappa'],1)

    def test_missing_not_unknown(self):
        scores=[dict(expected='u',a='u',direct=False),dict(expected='n',a='y',direct=True)]
        y,n,u=s.class_results([dict(reports=[dict(scores=scores)])])
        self.assertEqual((y['precision'],n['recall'],u['recall'],u['no_explicit']),(0,0,0,1))
        self.assertIsNone(u['precision'])

    def test_table_identity(self):
        group=dict(ordinal='1',rows='4',alerts='1',explicitImpactAlerts='0')
        item=dict(ordinal='1',item='1',rows='4',impact_marker='0')
        self.assertEqual(s.check_alerts([group],[item]),{'1':1})
        for bad in ([],[item,item],[dict(item,item='2')],[dict(item,rows='3')],[dict(item,impact_marker='1')]):
            with self.assertRaises(ValueError):
                s.check_alerts([group],bad)
        with self.assertRaises(ValueError):
            s.check_alerts([dict(group,alerts='4')],[item])

    def test_correction_demands_both_sides(self):
        def report(phase,answer,explicit):
            score=dict(direct=explicit,correct=True,expected=answer,a=answer,flags=[],gaps=[],missing=[],
                       inferred=not explicit)
            return dict(scores=[score],ids=[phase],end=phase,stale=[1] if phase==1 else [])
        r=dict(case='x',arm='open',plans=[dict(opening='direct')],effects=[],requests=[],steps=[],
               reports=[report(0,'y',True),report(1,'n',False),report(2,'u',True)])
        c=s.one_case(r)
        self.assertEqual((c['changes'],c['changes_explicit_both'],c['stale_reports']),(2,0,1))
        self.assertEqual((c['direct'],c['direct_cited'],c['recovered']),(2,2,3))

    def test_sample(self):
        self.assertEqual(s.nearest(range(1,13),.90),11)
        self.assertEqual(s.nearest([10,5],.025),5)


if __name__=='__main__':
    unittest.main()
