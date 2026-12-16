from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
import registry as r
import curator, reconcile, consensus
from sensitivity import connect,analysis,queries
from corroboration import parsed

class Tests(unittest.TestCase):
    def setUp(self):
        self.suffix=r.Suffix(['com','uk','co.uk','*.example','!city.example'])
    def test_suffix(self):
        s=self.suffix
        self.assertEqual(s.domain('cdn.news.outlet.co.uk'),'outlet.co.uk')
        self.assertIsNone(s.domain('co.uk'))
        self.assertIsNone(s.domain('district.example'))
        self.assertEqual(s.domain('district.city.example'),'city.example')
    def test_bad_citations(self):
        for x in ('file:///tmp/private','https://localhost/page','https://[::1]/p','https://example.com/','https://bad_host.com/1',None):
            self.assertIsNone(r.reference(x))
    def test_query_sensitivity(self):
        urls=['https://www.example.com/news?item=1','http://example.com/news/?item=2#intro']
        self.assertEqual(r.reference(urls[0]),r.reference(urls[1]))
        self.assertEqual(len(queries(urls,self.suffix)),2)
    def test_cutoff(self):
        self.assertIsNone(r.day('2026-12-15'))
        self.assertIsNone(parsed('31.02.2024'))
        self.assertEqual(str(parsed('29.02.2024')),'2024-02-29')
        self.assertIsNone(parsed('2024'))
    def test_hash(self):
        with TemporaryDirectory() as d:
            f=Path(d)/'wrong'
            f.write_text('different')
            with self.assertRaisesRegex(ValueError,'wrong source version'):
                r.snapshot(f,f,({},set()))
    def test_alias(self):
        x=r.Components()
        r.aliases(x,dict(id='1',name='Dramble, LLC',aliases=['Blue Bird Inc.'],relations=[dict(to='2')]))
        self.assertEqual(x.root('org:2'),x.root('name:blue bird'))
        self.assertEqual(x.root('name:dramble'),x.root('name:blue bird'))
        self.assertFalse(r.normalize('Undisclosed'))
    def test_event(self):
        names,events=r.Components(),r.Components()
        for i in range(4):
            obj=dict(id=str(i),parties=[dict(role='campaign',ref=str(i//2))],eventKey='shared' if i in (1,2) else '',
                     victim={},texts={},classification={},references=[])
            r.process(obj,events,names,self.suffix,set())
        self.assertEqual(events.root('0'),events.root('3'))
    def test_transitive(self):
        rows={str(i):dict(event=str(i),orgs={str(i//2)},refs={str((i+1)//2)}) for i in range(3)}
        self.assertEqual(len(r.pool(rows,'org')),2)
        self.assertEqual(len(r.pool(rows,'urls')),2)
        self.assertEqual(len(r.pool(rows)),1)
        self.assertEqual(len(r.pool(rows,'events')),3)
    def test_bfs(self):
        data=[dict(event=[i],org=[4+i],ref=[8],with_query=[9+i]) for i in range(3)]
        s=analysis(data,{'all':1,'retain_query':3,'ignore_high_frequency':3})
        self.assertEqual(s['all']['largest'],3)
        self.assertEqual(connect(data,['event','org']),[[0],[1],[2]])
    def test_hidden_prior(self):
        row=dict(timeline=True,body=True,published=True,confirmed=True,dates_ok=True,principal=True,
                 earlier=set(),component_exposure={'CA'})
        report,vault=r.screen({'one':row})
        self.assertEqual(report['flow']['direct_prior'],0)
        self.assertFalse(report['flow']['after_prior'])
        self.assertFalse(vault)
    def test_ratings(self):
        with TemporaryDirectory() as d:
            f=Path(d)/'votes'
            for v in ['W001|pass|D|-','W001|pass|U|-','W001|pass|X|W002','W001|pass|X|W001','W001|reject|L|W003','W002|hold|L|-']:
                f.write_text(v+'|long enough comment\nW002|hold|L|-|long enough comment\n')
                with self.assertRaises(ValueError): curator.check(f,{'W001','W002'})
    def test_stable(self):
        def canon(x):
            return reconcile.stable(x,dict(commitment=r.pin(x),counts={'pairs_same_day':2}))
        x=dict(links=[dict(eu=1,other=4),dict(eu=1,other=3)],secondary=[])
        y=deepcopy(x)
        y['links'].reverse()
        self.assertEqual(canon(x),canon(y))
        y['links'][1]['other']=3
        with self.assertRaises(ValueError): canon(y)
    def test_propagation(self):
        clear=dict(rating='clear',related=[])
        a=dict(R1=clear,R2=clear,R3=clear)
        b=dict(a,R1=dict(rating='uncertain',related=['R2','L1']))
        self.assertEqual(consensus.dependency_holds([], [a,b], a),{'R1','R2'})
        self.assertEqual(consensus.dependency_holds([dict(hold=True,left='R1',right='L1')],[a,a],a),{'R1'})
    def key(self):
        def q(seq):
            return dict(opening='a',quality='ok',key=[dict(answer=v[0],sources=[v[1]]) for v in seq])
        case=dict(claims=[q(['yB','nU','nU']),q(['yC','yC','yV'])],
                  updates=[dict(withdraws='B',id='U'),dict(withdraws='C',id='V')])
        return case,[('aa',deepcopy(case['claims'])) for _ in range(2)]
    def test_quorum(self):
        case,reviews=self.key()
        self.assertFalse(consensus.reconcile(case,reviews)[2])
        case['claims'][0]['key'][0]['sources']=['B','C']
        reviews[1][1][0]['key'][0]['sources']=['C']
        self.assertIn('support',consensus.reconcile(case,reviews)[2])
        with self.assertRaises(ValueError): consensus.reconcile(case,reviews[:1])
    def test_dispute(self):
        case,reviews=self.key()
        reviews[1][1][0]['quality']='flag'
        reviews[0][1][1]['key'][0]['answer']='u'
        reviews[0]=('ae',reviews[0][1])
        self.assertEqual(consensus.reconcile(case,reviews)[2],{'flagged','opening','answer'})
    def test_no_renewal(self):
        case,reviews=self.key()
        for a in [case['claims'],*[r[1] for r in reviews]]:
            a[1]['key'][2]['answer']='n'
        self.assertIn('revision',consensus.reconcile(case,reviews)[2])

    def test_unsupported_identity(self):
        from corrected import valid_receivers
        import corroboration,sensitivity
        from unittest.mock import patch
        def source(_):
            return [],[dict(name='Not Available'),dict(name='Sample College')]
        with patch.object(corroboration,'load_tables',source),patch.object(sensitivity,'load_tables',source):
            with valid_receivers():
                for module in [corroboration,sensitivity]:
                    self.assertEqual([v['name'] for v in module.load_tables(None)[1]],['','Sample College'])
            self.assertIs(corroboration.load_tables,source)
            self.assertIs(sensitivity.load_tables,source)
    def test_citation_leverage(self):
        from leverage import impact
        data=[dict(event=[i],org=[4+i],ref=[8],with_query=[9+i]) for i in range(3)]
        row=impact(data)
        self.assertEqual(row['groups'],1)
        self.assertEqual(row['ref']['dominant_relief'],2)
        self.assertEqual(row['org']['dominant_relief'],0)
    def test_agreement(self):
        from public import agreement
        self.assertEqual(agreement([[1,1],[1,1]]),(4,.5,0.))
        self.assertEqual(agreement([[4,0],[0,0]]),(4,1.,None))

    def test_independent_blind_projection(self):
        from projections import batch
        p=dict(org='placeholder',day='2001-01-01',interval='08:00-12:00',alert='example',
               claims=[dict(text='target',key=['private'],opening='e')],sources={},updates=[])
        cases={'R%03d'%n:p for n in range(21)}
        orders=[]
        for panel in 'YZ':
            items=batch(cases,panel,0)+batch(cases,panel,1)
            ids=[k['id'] for k in items]
            self.assertEqual(set(ids),set(cases))
            self.assertEqual(len(ids),len(cases))
            self.assertTrue(all(k['claims']==['target'] for k in items))
            orders.append(ids)
        self.assertNotEqual(*orders)
    def test_adjudication(self):
        from judge import ruled
        panel=[dict(sources={'B':1,'C':1},updates=[],issues=[dict(id='R001.1',options=[['y:B']]*3)])]
        with TemporaryDirectory() as d:
            f=Path(d)/'reviews'
            f.write_text('R001.1|y:C|y:B|y:B|Unproposed evidence set.\n')
            with self.assertRaises(ValueError): ruled(f,panel)

if __name__=='__main__': unittest.main()
