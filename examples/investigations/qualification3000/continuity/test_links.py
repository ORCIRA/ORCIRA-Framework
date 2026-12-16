from lineage11 import *
from unittest import TestCase
class LinkTest(TestCase):
    def pair(self,a='distinct',b='distinct',mandatory=False,protected=False,fixed=None):
        t=('R100','L410')
        return decide_pairs({'T':t},[{'T':dict(rating=v)} for v in (a,b)],
            {t} if mandatory else set(),{t} if protected else set(),fixed or set())
    def test_support_required(self):
        for a,b in product(('distinct','template','event','uncertain'),repeat=2):
            held,initial,c=self.pair(a,b)
            self.assertEqual(initial,{'R100','L410'})
            self.assertEqual(held,set() if a==b=='distinct' else initial)
    def test_nonoverridable(self):
        for fixed in [dict(mandatory=True),dict(protected=True)]:
            h,d,c=self.pair(**fixed)
            self.assertEqual(h,d)
            self.assertEqual(c['cleared'],0)
    def test_unlinked_warning(self):
        self.assertEqual(self.pair(fixed={'R100'})[0],{'R100'})
    def test_one_rating(self):
        with self.assertRaises(ValueError):decide_pairs({'T':('R001','L001')},[{'T':dict(rating='distinct')}],set(),set(),set())
    def test_all_links(self):
        a,b,c='R100','R090','R080'
        rows=[{a:dict(rating='hold',related=[b,c]),b:dict(rating='uncertain',related=[a])},
              {c:dict(rating='hold',related=[])}]
        warnings,auto,refs,fixed=links({a,b,c},[],rows,[],{})
        self.assertEqual(warnings,{(c,a),(b,a)})
        self.assertEqual(fixed,{c})
        self.assertEqual(auto|refs,set())
    def test_past(self):
        c='R001'
        warnings,auto,refs,fixed=links({c},[],[{c:dict(rating='hold',related=['L001','L186','L307','L308'])}],[],{})
        self.assertEqual(len(refs),3)
        self.assertEqual(warnings-refs,{(c,'L308')})
