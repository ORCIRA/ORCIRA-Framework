"""Exercise adversarial citation and recheck errors without investigator records."""
from workshop import Desk,ARMS,graphs
import unittest

def desk(arm='17'):
    p=dict(org='example',day='day',interval='UTC',alert='Review notice.',claims=[dict(text='hidden')],
        sources={k:dict(label=k,text='observation')for k in 'ABCD'},
        updates=[dict(id='U',withdraws='B',text='revision'),dict(id='V',withdraws='U',text='later')])
    return Desk(dict(arm=arm,correction=1,codes={'x':1}),{1:p})
class DeskTests(unittest.TestCase):
    def test_blind_plans(self):
        for a in ARMS:
            d=desk(a)
            self.assertEqual('hidden' in d.prompt(),a.startswith('G'))
            self.assertNotIn('Prove each',d.prompt())
            d.stages=['first plan']
            self.assertEqual('Prove each' in d.prompt(),a.endswith('17'))
    def test_unknown_or_alternative_evidence(self):
        for a in ARMS:
            d=desk(a)
            d.stages=['original','second'];d.extra='extra'
            q='-' if a=='N'else 'Q4'
            draft=f'x|1|{q}|0|u|-|-|incomplete record|record missing|obtain the ledger'
            dependent=f'x|2|{q}|1|n|-|1|second claim|first finding|-'
            self.assertIn('no_citation',d.execute(['report'],draft+'\n'+dependent))
            with_record=dependent.replace('|n|-|1|','|n|C|-|')
            self.assertIn('replaces B',d.execute(['report'],draft+'\n'+with_record))
            self.assertEqual(len(d.queries),1)
            self.assertEqual(d.current['x'][1]['a'],'u')

    def test_navigation_and_proof_stay_separate(self):
        d=desk();d.stages=['first','final'];d.extra='additional'
        original='x|1|Q4|0|y|B|-|first|record|-'
        next_row='x|2|Q4|1|y|-|-|second|prior evidence|-'
        self.assertIn('no_citation',d.execute(['report'],original+'\n'+next_row))
        self.assertIn('replaces B',d.execute(['report'],original+'\n'+next_row.replace('|y|-|-|','|y|-|1|')))
        self.assertEqual(d.submissions[0]['x'][2]['uses'],[1])
        self.assertIn('dependency',d.execute(['update'],'-'))
        self.assertEqual(len(d.submissions),1)

    def test_common_check_retains_attempts(self):
        for a in ARMS:
            d=desk(a)
            d.stages=['original','second'];d.extra='extra'
            q='-' if a=='N'else 'Q4'
            r=f'x|1|{q}|0|y|-|-|claim|basis|-'
            self.assertIn('no_citation',d.execute(['report'],r))
            self.assertEqual(d.current['x'],{})
            self.assertEqual(len(d.queries),1)
            v=r.replace('|y|-|','|y|B|')
            self.assertIn('replaces B',d.execute(['report'],v))
            self.assertIn('retired',d.execute(['update'],'-'))
            self.assertIn('replaces U',d.execute(['update'],v.replace('|B|','|U|')))
            self.assertIn('FINISHED',d.execute(['update'],v.replace('|B|','|V|')))
            self.assertEqual([s['x'][1]['refs']for s in d.submissions],list('BUV'))

if __name__=='__main__':unittest.main()
