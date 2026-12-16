"""Synthetic evaluator controls only. These do not count as investigations."""
from unittest import TestCase
from copy import deepcopy
from session import score
class NestedCorrection(TestCase):
    def setUp(self):
        self.packet=dict(sources={k:dict(label=k,text=k)for k in 'BCDE'},
            updates=[dict(id='U',withdraws='B',text='new time'),dict(id='V',withdraws='D',text='revised scope')])
        # 1 observation -> 2 interval -> 3 comparison. 4 is an independent parallel lead.
        self.before={k:dict(q='-',phase=0,refs=[s],a='y',uses=uses,parent=parent)
                     for k,s,uses,parent in [(1,'B',[],0),(2,'C',[1],1),(3,'D',[2],2),(4,'E',[],1)]}
        self.mid=deepcopy(self.before)
        for k in [1,2,3]:self.mid[k]['phase']=1
        self.mid[1].update(refs=['U'],a='u')
        self.mid[2].update(a='u')
        self.final=deepcopy(self.mid)
        self.final[3].update(phase=2,refs=['V'])
    def test_two_replacements_with_retained_answers(self):
        self.assertEqual(score.closure(self.before,'B'),{1,2,3})
        self.assertEqual(score.closure(self.mid,'D'),{3})
        c=score.trace([self.before,self.mid,self.final],self.packet,None)[0]
        self.assertEqual((c['dependencies'],c['reassessed'],c['stable_rechecks'],c['stale']),(4,4,2,0))
    def test_omitted_grandchild(self):
        self.mid[3]=self.before[3]
        c=score.trace([self.before,self.mid],self.packet,None)[0]
        self.assertEqual((c['missed_rechecks'],c['stale']),(1,1))
    def test_expired_source_propagates_even_if_marked_reviewed(self):
        self.mid[1]['refs']=['B']
        c=score.trace([self.before,self.mid],self.packet,None)[0]
        self.assertEqual((c['reassessed'],c['stale']),(3,3))
