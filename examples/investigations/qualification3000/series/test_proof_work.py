"""Controls for versioned work. These assertions add no trial events."""
from proof_work import categorize,interval,answer_history,ARMS,f
import unittest

def item(phase,*uses,answer='y',parent=None):
    return dict(phase=phase,uses=uses,a=answer,parent=parent)

class Work(unittest.TestCase):
    def test_reused_version_only_once(self):
        first={1:item(0),2:item(0,1),3:item(0,1)}
        revision={**first,2:item(1,1,answer='n')}
        c=categorize([first,revision])
        self.assertEqual([c[k]for k in ('assessments','used','standalone','changed')],[4,1,3,1])

    def test_first_use_later_and_new_answer_version(self):
        first={1:item(0),2:item(0,parent=1)}
        revision={**first,3:item(1,1)}
        last={**revision,1:item(2),3:item(2,2,answer='u')}
        c=categorize([first,revision,last])
        self.assertEqual([c[k]for k in ('initial_used','revision_used','standalone','stable','changed','added')],[2,0,3,1,1,1])

    def test_paired_identical_cost_ratio(self):
        records=[{arm:((),dict(total=x,initial=x,revision=0))for arm in ['17','N']}
                 for x in range(1,11)]
        for width in (1,5):
            d=interval(records,'N',width)
            self.assertEqual(d['ratio'],[1,1,1])
            self.assertEqual(d['extra_per_case'],[0,0,0])

    def test_unanswered_question_has_no_dependency_to_reopen(self):
        old={1:dict(refs=['B'],uses=[]),2:dict(refs=['A'],uses=[1])}
        self.assertEqual(f.closure(old,'B'),{1,2})
        claims=[dict(key=[None]*3) for _ in range(3)]
        grades={a:[('111','111',x) for x in ('YN-','YY-','YN-')] for a in ARMS}
        result=answer_history([(claims,grades,None)])
        self.assertEqual(result['17'],{'111':2,'000':1})

    def test_navigation_without_proof(self):
        c=categorize([{1:item(0),2:item(0,parent=1)}])
        self.assertEqual(c['initial_standalone'],2)
        self.assertEqual(c['used'],0)

if __name__=='__main__':unittest.main()
