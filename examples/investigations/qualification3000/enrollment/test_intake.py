"""Process controls only. These deliberately synthetic unit inputs can never enroll."""
import copy,json,tempfile,unittest
from pathlib import Path
from check import parse,verdict
from reader import opening,reviews,review_receipt,digest
from intake import projection,check_files,commit
from lineage import features,similarity,shape
from comparison import compare,resolve,joint_stats

def artificial(i):
    return f"""@|A{i:02}|test{i}|mechanism{i}|2025-01-01|10:00-10:45|artificial{i}
B|m|s1
C|n|s2
D|o|s3
E|p|s4
U|B|s5
V|C|s6
?|a|one|n:BC|y:CU|y:UV
?|a|two|y:BD|y:DU|y:DU
?|e|three|u:E|u:E|u:E
"""

class Controls(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder=Path(self.tmp.name)
        self.data=''.join(artificial(i) for i in range(1,16))
        self.path=self.folder/'fixtures.txt'
        self.path.write_text(self.data)
        self.case=parse(self.path)[0]
        self.visible=projection(self.case,'R001')
        (self.folder/'packet.json').write_text(json.dumps([self.visible]))
        (self.folder/'opening.txt').write_text('R001 aae\n')
        (self.folder/'locked').write_text(digest(self.folder/'opening.txt'))
        (self.folder/'review.txt').write_text('@ R001\nn:CB|y:CU|y:UV|ok|observed change\ny:BD|y:DU|y:DU|ok|same conclusion\nu:E|u:E|u:E|ok|unavailable coverage\n')
    def test_pin(self):
        check_files()
    def test_controlled_projection(self):
        self.assertEqual(set(self.visible),{'id','org','day','interval','alert','sources','updates','claims'})
        self.assertEqual(self.visible['claims'],['one','two','three'])
        secret=copy.deepcopy(self.case)
        secret['claims'][0]['key'][0]['answer']='u'
        secret.update(mechanism='changed',code='H11')
        self.assertEqual(self.visible,projection(secret,'R001'))
        self.assertNotEqual(commit(secret),commit(self.case))
    def test_version_rejection(self):
        for x,y in [('y:CU','y:BC'),('y:UV','y:CV'),('n:BC','n:CC'),('V|C','V|B'),('n:BC','y:BC'),
                    ('a|one','e|one'),('10:45','09:50'),('A02','A01'),('test2|','test1|')]:
            with self.subTest(y=y):
                self.path.write_text(self.data.replace(x,y,1))
                with self.assertRaises(ValueError):
                    parse(self.path)
    def test_source_variants(self):
        self.assertEqual(verdict('y:CB,D',set('BCD'))['sources'],['BC','D'])
        for k in ['u:-','y:C,CD','n:BC,CB','y:','u:BB']:
            with self.assertRaises(ValueError):
                verdict(k,set('BCDE'))
    def test_no_early_credit(self):
        plan,answers=review_receipt(self.folder)
        v,conflicts=compare(self.case,plan['R001'],answers['R001'])
        self.assertFalse(conflicts)
        self.assertEqual((v['clear_key'],v['all_verdicts'],v['answer_with_common']),(1,1,9))
        self.assertEqual(joint_stats(v)['kappa'],1)
        a=answers['R001']
        a[1]['key'][1]['sources']=['D']
        b,c=compare(self.case,'aae',a)
        self.assertTrue(c)
        self.assertEqual((b['clear_key'],b['all_verdicts'],b['answer_with_common']),(0,1,8))
        a[1]['key'][1]['sources']=['DU','CD']
        b,c=compare(self.case,'aae',a)
        self.assertEqual((b['clear_key'],b['answer_with_exact'],b['answer_with_common']),(1,8,9))
        a[1]['quality']='flag'
        self.assertEqual(compare(self.case,'aae',a)[0]['clear_key'],0)
    def test_late_edit(self):
        (self.folder/'opening.txt').write_text('R001 aea\n')
        with self.assertRaises(ValueError):
            review_receipt(self.folder)
    def test_unknown_and_missing(self):
        p=self.folder/'review.txt'
        p.write_text(p.read_text().replace('u:E','u:-'))
        v=review_receipt(self.folder)[1]
        self.assertEqual(compare(self.case,'aae',v['R001'])[0]['all_supported'],0)
        p.write_text(p.read_text().replace('u:-','n:-'))
        with self.assertRaises(ValueError):
            review_receipt(self.folder)
    def test_noise_and_reuse(self):
        a=features(dict(summary='Yard held record N4 under review',records=['Material change']))
        b=features(dict(summary='Yard held record N5 under review',records=['Material change.']))
        self.assertTrue(similarity(a,b)['same_record'])
        self.assertTrue(similarity(a,b)['phrases'])
        copycase=copy.deepcopy(self.case)
        copycase['org']='another'
        copycase['claims'].reverse()
        self.assertEqual(shape(self.case),shape(copycase))
    def test_chain_quarantine(self):
        cases=['R001','R002','R003']
        ratings={k:{'decisions':{i:dict(rating='clear',related=[]) for i in cases}} for k in ('I1','I2')}
        ratings['I1']['decisions']['R001']=dict(rating='uncertain',related=['L002'])
        ratings['I2']['decisions']['R002']=dict(rating='uncertain',related=['L002'])
        counts,held=resolve(cases,[],ratings)
        self.assertEqual(held,set(cases[:2]))
        self.assertEqual(counts['same_decision'],1)

if __name__=='__main__':
    unittest.main()
