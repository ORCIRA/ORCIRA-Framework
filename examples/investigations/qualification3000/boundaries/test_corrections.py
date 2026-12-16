from corrections import exposure,validate
import unittest

def example(previous,interim,final):
    claim={'key':[dict(sources=p,answer=a) for p,a in zip((previous,interim,final),'yyn')]}
    entry=dict(claims=[claim],updates=[dict(id='U',withdraws='B'),dict(id='V',withdraws='C')])
    return exposure([entry])

class Bounds(unittest.TestCase):
    def test_optional(self):
        r=example(['BD','E'],['CU'],['V'])
        validate({'fixture':r})
        self.assertEqual([r[k] for k in ('necessary','possible','variable','cases_variable')],[1,2,1,1])
        self.assertEqual(r['stable_both'],0)
    def test_necessary(self):
        r=example(['BD','BE'],['CU'],['V'])
        self.assertEqual((r['stable_both'],r['changed_both']),(1,1))
        self.assertEqual((r['cases_variable'],r['cases_stable_retired']),(0,1))
    def test_new_evidence(self):
        r=example(['E'],['CU'],['V'])
        self.assertEqual(r['stable_new_without_old'],1)
    def test_missing_alternative(self):
        with self.assertRaises(ValueError):example([],['E'],['V'])
    def test_wrong_count(self):
        r=example(['BD'],['CU'],['V'])
        r['possible']=0
        with self.assertRaises(ValueError):validate({'changed':r})
