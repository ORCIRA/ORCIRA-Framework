from field import *
from score import evaluate,trace
from roster import reserve_check
from unittest import TestCase
from tempfile import TemporaryDirectory

def case():
    return dict(org='Fictional',day='day',interval='08:00-09:00',alert='Was there a change?',
        sources=dict(B=dict(label='source',text='earlier'),C=dict(label='source',text='separate')),
        updates=[dict(id='U',withdraws='B',text='newer'),dict(id='V',withdraws='C',text='other')],
        claims=[dict(text='claim',opening='a',key=[dict(answer='y',sources=['B'])])])
def runner(arm='11'):
    return Run(dict(arm=arm,correction=1,codes={str(i):i for i in range(1,6)}),{i:case() for i in range(1,6)})
plan='\n'.join(str(i)+'|what?' for i in range(1,6))
report='\n'.join(str(i)+'|1|history|0|y|B|-|change|evidence|-' for i in range(1,6))

class Tests(TestCase):
    def test_blind(self):
        x=runner()
        self.assertNotIn('earlier',x.prompt())
        self.assertNotIn('claim',x.prompt())
        with self.assertRaises(ValueError):x.execute(['rule','Q1'],'')
        with self.assertRaises(ValueError):x.accept('plan',plan)
        x.accept('open',plan)
        with self.assertRaises(ValueError):x.accept('open',plan)
        self.assertIn('earlier',x.accept('plan',plan))
        self.assertNotIn('newer',x.prompt())
        self.assertIn('newer',x.accept('report',report))
        with self.assertRaises(ValueError):x.accept('update',report.splitlines()[0])
        self.assertEqual(len(x.stages),3)
        x.accept('update',report.splitlines()[0].replace('|B|','|U|'))
        self.assertIn('FINISHED',x.accept('update','-'))
        with self.assertRaises(ValueError):x.accept('update','-')
    def test_arms(self):
        x=runner('N')
        x.accept('open',plan)
        with self.assertRaises(ValueError):x.execute(['rule','Q1'],'')
        self.assertIn('claim',runner('G11').prompt())
        self.assertNotIn('Open questions',runner('11').accept('open',plan))
        self.assertIn('Open questions',runner('12').accept('open',plan))
    def test_recheck(self):
        x=runner()
        x.accept('open',plan);x.accept('plan',plan)
        x.accept('report',report+'\n1|2|history|1|y|C|1|second|linked|-')
        self.assertEqual(closure(x.current['1'],'B'),{1,2})
        initial=x.current['1']
        x.accept('update',report.splitlines()[0].replace('|B|','|U|'))
        stats,*_=trace([initial,x.current['1']],case(),x.g)
        self.assertEqual((stats['missed_rechecks'],stats['stale']),(1,1))
    def test_equivalent_proof(self):
        x=runner()
        x.accept('open',plan);x.accept('plan',plan);x.accept('report',report.replace('|B|','|C|'))
        grade=['1','1','Y',[],[],[],[],'-']
        c=evaluate(case(),'11',[['a'],['b']],[x.current['1']],[grade],dict(disputed=[],source_review=False))['counts']
        self.assertEqual(c['supported'],1)
        for ans in ('-','y','U','N'):
            grade[2]=ans
            self.assertFalse(evaluate(case(),'11',[['a'],['b']],[x.current['1']],[grade],dict(disputed=[],source_review=False))['counts']['supported'])
    def test_reserve(self):
        item={k:pin(k) for k in ['event','organization','template','provider','family','exhibit_set']}
        self.assertEqual(reserve_check([item],[]),0)
        with self.assertRaises(ValueError):reserve_check([item],[],True)
        with self.assertRaises(ValueError):reserve_check([item,item],[])
        for key in item:
            o={k:pin([k,1]) for k in item}
            o[key]=item[key]
            with self.assertRaises(ValueError):reserve_check([item],[o])
    def test_graph(self):
        self.assertEqual(GRAPHS['11'].q.keys(),GRAPHS['12'].q.keys())
        for g in GRAPHS.values():
            self.assertEqual(len(g.q),532)
            self.assertEqual(sum(map(len,g.next.values())),1404)
            self.assertIn('Q4 ',g.edges('Q1','y',True))
            self.assertNotIn('Q4 ',g.edges('Q1','n',True))
