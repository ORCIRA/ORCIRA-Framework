import tempfile, unittest
from pathlib import Path
from relationships import groups
from selection import choose
from judge import ruled,openings

class Reservation(unittest.TestCase):
    def setUp(self):
        self.cases={c:dict(code=c) for c in ['A01','A02','B01','C01']}
    def test_prior_with_bridge(self):
        clusters=groups(self.cases,[('A01','A02','shared'),('A02','L002','shared')])
        pick,why=choose(self.cases,clusters,{})
        self.assertEqual(set(pick),{'B01','C01'})
        self.assertEqual(why['A01'],'development overlap')
    def test_one_per_cluster(self):
        c=groups(self.cases,[('A01','B01','shared'),('B01','C01','shared')])
        pick,why=choose(self.cases,c,{})
        self.assertEqual(len(pick),2)
        self.assertIn('A02',pick)
        self.assertEqual(list(why.values()).count('related proposal'),2)
        self.assertEqual(choose(self.cases,list(reversed(c)),{}),(pick,why))
    def test_unresolved_contagion(self):
        c=groups(self.cases,[('A01','B01','shared'),('B01','C01','unresolved')])
        self.assertEqual(choose(self.cases,c,{})[0],['A02'])
        self.assertEqual(choose(self.cases,c,{'A02'})[0],[])
    def test_quota(self):
        c=groups(self.cases,[])
        pick,why=choose(self.cases,c,{},3,1)
        self.assertEqual({p[0] for p in pick},set('ABC'))
        self.assertEqual(choose(self.cases,c,{},4,1)[0][:3],pick)
        with self.assertRaises(ValueError):
            choose(self.cases,c+c,{})
    def test_choice_enforcement(self):
        case={'sources':{'B':{},'C':{}},'updates':[dict(id='U',withdraws='B'),dict(id='V',withdraws='C')],
            'issues':[dict(id='T.1',options=[['y:B','y:C'],['n:CU'],['u:UV']])]}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test'
            for bad in ['T.1|y:B|n:U|u:UV','T.1|n:C|n:CU|u:UV','T.1|y:B|n:CU|u:CU']:
                p.write_text(bad+'|evidence limits')
                with self.assertRaises(ValueError):
                    ruled(p,[case])
            p.write_text('T.1|y:B,C|n:CU|u:UV|evidence limits')
            self.assertFalse(ruled(p,[case])['T.1']['hold'])
            p.write_text('T.1|hold|ambiguous interval')
            self.assertTrue(ruled(p,[case])['T.1']['hold'])

if __name__=='__main__':
    unittest.main()
