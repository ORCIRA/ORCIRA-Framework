"""Exercise only simulated labels. No report archive or answer keys needed."""
import unittest
from workshop import ARMS, trial, graphs

class Workshop(unittest.TestCase):
    def run_for(self,arm):
        p=dict(org='Example',day='Day',interval='T',alert='A notice was published.',
               claims=[dict(text='HIDDEN')],updates=[dict(id='U',withdraws='A',text='Changed.')])
        return trial.Trial(dict(arm=arm,codes={'X':1},correction=1),{1:p})

    def test_first_plan(self):
        prompt=self.run_for('N').prompt()
        self.assertNotIn('HIDDEN',prompt)
        for a in ARMS:
            run=self.run_for(a)
            if a.startswith('G'):self.assertIn('Assigned / HIDDEN',run.prompt())
            else:self.assertEqual(run.prompt(),prompt)
            run.stages=['prior plan']
            self.assertEqual(graphs['16'].policy['completion'] in run.prompt(),a in ('16','G16'))
            self.assertEqual('prior plan' in run.prompt(),a in ('16','G16'))

    def test_revisions(self):
        for a in ARMS:
            run=self.run_for(a)
            run.stages=['one','two','three']
            run.current['X']={1:dict(refs=['A'],uses=[]),2:dict(refs=['B'],uses=[1]),
                              3:dict(refs=['B'],uses=[]),4:dict(refs=['B'],uses=[2])}
            self.assertIn('withdraws and replaces A',run.prompt())
            self.assertEqual('Revisit [1, 2, 4]' in run.prompt(),a in ('16','G16'))

if __name__=='__main__':unittest.main()
