from datetime import date
from itertools import product
from unittest import TestCase
from observed import compare,controls,contrast,dates,index,quorum,slots,unpack,YEARS
from reconstruct import flags,parse


class Evidence(TestCase):
    def test_equality_and_crossing(self):
        for target,answer in ((79,'Y'),(80,'N'),(81,'N')):
            self.assertEqual(compare([target,71,96,143,104],20),answer)
        self.assertEqual(compare([0,0,0,0,1],20),'U')
        self.assertEqual(compare([80,0,100,130,101],20),'Y')

    def test_missing_at_each_position(self):
        for index,bad in product(range(5),(None,False,1.5,-1)):
            values=[80,101,102,103,104]
            values[index]=bad
            self.assertEqual(compare(values,20),'U')

    def test_three_valued(self):
        for series in product('UNY',repeat=3):
            for k in range(1,4):
                answers={sum(x=='Y' for x in resolved)>=k
                         for resolved in product(*['NY' if c=='U' else c for c in series])}
                self.assertEqual(quorum(series,k),'U' if len(answers)!=1 else 'Y' if True in answers else 'N')

    def test_parallel_no_time_merge(self):
        self.assertEqual(quorum([quorum(s,2) for s in ['YNN','NYN','NNY']],1),'N')
        self.assertEqual(quorum([quorum(s,2) for s in ['YUN','NNN']],1),'U')
        self.assertEqual(quorum([quorum(s,2) for s in ['YUN','NYY']],1),'Y')

    def test_duplicate_conflict_unit_population_time(self):
        row=dict(timestamp='2020123123',agent='user',granularity='hourly',
                 access='all-access',project='en.wikipedia',views=5)
        def slot(rows):return unpack(rows,'en',2020)[0].get(2020123123)
        self.assertEqual(slot([row]),5)
        for bad in ({},{'views':6},{'views':False},{'views':'6'}, {'views':-1}, {'agent':'other'},
                    {'access':'other'},{'project':'es.wikipedia'},{'granularity':'daily'}):
            self.assertIsNone(slot([row,{**row,**bad}]))
            if bad and bad!={'views':6}:self.assertIsNone(slot([{**row,**bad}]))
        for t in ['2021020100','2020123124','2020023000','2020123122','oops']:
            self.assertIsNone(slot([{**row,'timestamp':t}]))

    def test_calendar(self):
        self.assertEqual(slots(date(2021,1,1),3)[1],2020122503)
        self.assertEqual(slots(date(2020,3,7),23)[1],2020022923)
        days=index(['/wiki/Incidents/'+t for t in ('2018-02-29_x','20170228-A','2017-02-28_B','20160229-x','2020-02-29')])
        self.assertEqual(days,{date(2017,2,28):2,date(2020,2,29):1})

    def test_pairing_is_deterministic_and_not_reused(self):
        days=[date(2019,1,d) for d in (8,22,23)] + [date(2022,8,1)]
        pairs=controls(days)
        self.assertEqual(pairs,controls(list(reversed(days))))
        self.assertNotIn(days[-1],pairs)
        self.assertEqual(len(pairs),len(set(pairs.values())))
        for d,t in pairs.items():
            self.assertEqual(d.weekday(),t.weekday())
            self.assertEqual(d.year,t.year)
            self.assertTrue(all(abs((t-x).days)>1 for x in days))

    def test_unknown_bounds_including_control(self):
        blocks={str(y):{} for y in YEARS}
        blocks['2020']={k:1 for k in ('YU','UN','NU','UY','UU')}
        s=contrast(blocks)
        self.assertIsNone(s['difference'])
        self.assertEqual(s['bounds'],[-0.6,0.6])
        self.assertEqual(s['undefined'],10000)

    def test_new_proof_with_same_verdict(self):
        r=['N','ABCEH','-']
        self.assertFalse(flags(['N','ABCDE','-'],r)['supported'])
        self.assertEqual(flags(['N','ABCDE','-'],r)['unsupported'],1)
        self.assertFalse(flags(['U','ABC','-'],['U','ABC','SLOT1'])['supported'])

    def test_no_silent_missing_or_duplicate_submission(self):
        line='k|0|U|AB|SLOT3|U|S|SERVICE'
        for text in (line,line+'\n'+line,''):
            with self.assertRaises(ValueError):parse(text,['k'])
