from run import *
import unittest
fixture=f.module('trial_fixture',T/'test_context.py')
from context import PROMPT

class Workshop(unittest.TestCase):
    def test_stages(self):
        previous=trial.suggestion
        self.addCleanup(setattr,trial,'suggestion',previous)
        trial.suggestion=lambda _:None
        for a in h.ARMS:
            cue=a in ('cue','Gcue')
            r=Join(dict(arm=a,codes={str(i):i for i in range(5)},correction=1),{i:fixture.packet() for i in range(5)})
            opening=r.execute(['start'],'')
            self.assertEqual('Hidden objective' in opening,a.startswith('G'))
            self.assertNotIn(WORDS,opening)
            before=fixture.send(r,'open','Which item appeared?')
            self.assertEqual(before.count(WORDS),int(cue))
            self.assertNotIn(PROMPT,before)
            self.assertNotIn('Hidden objective',before)
            first=fixture.send(r,'plan','Which version was it?')
            self.assertNotIn('Record A',first)
            self.assertNotIn(WORDS,first)
            pair=fixture.send(r,'request','AB|What happened?')
            self.assertNotIn('Record C',pair)
            chosen=fixture.send(r,'follow','C|Which record supports it?')
            self.assertEqual(chosen.count(WORDS),int(cue))
            self.assertNotIn('Record D',chosen)
            packet=fixture.send(r,'new','-')
            self.assertNotIn(WORDS,packet)
            self.assertIn('Record D',packet)
    def test_matched_versions(self):
        self.assertIs(f.GRAPHS['15'],f.GRAPHS['cue'])
        self.assertIn(WORDS,(HERE/'PROTOCOL.md').read_text())
        self.assertEqual(len(h.ARMS),7)

class Selection(unittest.TestCase):
    def test_multiple_proofs_and_gaps(self):
        from record_budget import frontier
        case=fixture.packet()
        case['claims']=[dict(key=[dict(sources=proofs)]) for proofs in (['A','BC'],['D'],['ABCD'])]
        curve=frontier(case)
        self.assertEqual([curve[k]['best'] for k in (2,3,4,5,6)],[2,2,3,3,3])
        self.assertEqual([curve[k]['complete'] for k in (2,3,4,5,6)],[0,0,1,1,1])
        fixed=frontier(case,set('BC'))
        self.assertEqual(fixed[2]['best'],1)
        self.assertEqual(fixed[3]['best'],2)
