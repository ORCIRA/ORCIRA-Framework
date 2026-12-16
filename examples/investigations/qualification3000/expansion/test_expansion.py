from measures import *
from unittest import TestCase
from tempfile import TemporaryDirectory
from roster import reserve_check
from origins import identity

def packet():
    return dict(code='A',org='Example',day='day',interval='time',alert='Possible change',mechanism='correction',
                sources={'A':dict(label='record',text='first observation')},
                updates=[dict(id='B',withdraws='A',text='replacement'),dict(id='C',withdraws='B',text='further correction')],
                claims=[dict(text='initial question',opening='a',key=[dict(answer='y')]),
                        dict(text='later question',opening='e',key=[dict(answer='u')])])
def fake(arm='11'):
    return Run(dict(arm=arm,correction=1,codes={str(n):n for n in range(1,6)}),{n:packet() for n in range(1,6)})
plan='\n'.join(f'{i}|question?' for i in range(1,6))
blank='\n'.join(f'{i}|-' for i in range(1,6))
class Tests(TestCase):
    def test_staged_questions(self):
        for arm in ARMS:
            r=fake(arm)
            with self.assertRaises(ValueError):r.execute(['new'],plan)
            self.assertEqual('initial question' in r.prompt(),arm.startswith('G'))
            self.assertNotIn('first observation',r.execute(['open'],plan))
            self.assertIn('first observation',r.execute(['plan'],plan))
            with self.assertRaises(ValueError):r.execute(['report'],'')
            with self.assertRaises(ValueError):r.execute(['new'],blank+'|other')
            r.execute(['new'],blank)
            with self.assertRaises(ValueError):r.execute(['new'],plan)
            self.assertEqual(len(r.stages),2)
    def test_discovery(self):
        x=timing_counts(packet(),[[],[],['q']],('10','00','YU'),'11',{0:'B',1:'A'})
        self.assertEqual((x['alert_plan'],x['alert_lost'],x['alert_recovered'],x['emerging_new_supported']),(0,1,1,1))
        x=timing_counts(packet(),[[],[],['q']],('01','11','Y-'),'11',{0:'A',1:'E'})
        self.assertEqual((x['alert_recovered'],x['emerging_recovered'],x['any_plan_or_new'],x['any_supported']),(0,0,2,1))
        with self.assertRaises(ValueError):timing_counts(packet(),[[],[],['-']],('00','00','Y-'),'01',{0:'A',1:'E'})
    def test_blind_grades(self):
        with TemporaryDirectory() as tmp:
            d=Path(tmp)
            save(d/'sizes.json',[('r1','x',2,[1],[1]),('r2','x',2,[1],[1])])
            g='r1|10|10|YU|-|-|-|-|-|01\nr2|10|10|YN|-|-|-|-|-|01'
            (d/'grades.txt').write_text(g)
            self.assertEqual(grade_check.parse(d,True),dict(r1='01',r2='01'))
            self.assertEqual(len(grade_check.parse(d)['r1']),8)
            (d/'grades.txt').write_text(g[:-1]+'0')
            with self.assertRaises(ValueError):grade_check.parse(d)
    def test_shared_provider(self):
        a=identity(packet(),pin('provider'))
        b={key:pin(['other',value]) for key,value in a.items()}
        self.assertEqual(reserve_check([a],[b]),1)
        with self.assertRaises(ValueError):reserve_check([a],[dict(b,provider=a['provider'])])
    def test_groups(self):
        rows={i:dict(n=i) for i in range(101,126)}
        spec=allocation(rows)
        for b in BLOCKS:
            g=[v for k,v in spec.items() if k[1:3]==str(b)]
            self.assertEqual(len({v['correction'] for v in g}),1)
            self.assertEqual({v['arm'] for v in g},set(ARMS))
            for v in g:self.assertEqual(set(v['codes'].values()),set(range(5*b-4,5*b+1)))
