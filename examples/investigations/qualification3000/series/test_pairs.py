"""Synthetic scoring controls. Do not add to enrollment."""
import unittest
from collections import Counter
from paired_answers import paired

def sample(a,b):
    claims=[dict(opening='a',key=[dict(answer='y')]*len(a)),
            dict(opening='e',key=[dict(answer='u')]*len(a))]
    grades={'17':[('10','10',x)for x in a],'N':[('00','10',x)for x in b]}
    work={'17':Counter(work_total=4,safe=1,complete_reconstruction=1),
          'N':Counter(work_total=3,safe=0,complete_reconstruction=0)}
    return paired([(claims,grades,work)],'N')

class Paired(unittest.TestCase):
    def test_equal_count_different_questions(self):
        d=sample(['Y-'],['-U'])
        self.assertEqual(d['events'],{'tied':1})
        self.assertEqual(d['support'],{'candidate':1,'other':1})
        self.assertEqual(d['work_tradeoffs']['cases'],1)
        self.assertNotIn('work_identical',d)

    def test_same_support_different_audit(self):
        d=sample(['Y-'],['Y-'])
        self.assertEqual(d['support'],{'both':1,'neither':1})
        self.assertEqual(d['work_identical'],{'candidate':4,'other':3,'cases':1})
        self.assertEqual(d['identical_complete_reconstruction'],{'candidate':1})
        self.assertEqual(d['plan_given_alert_candidate'],{'both':1})

    def test_replacements_are_one_event_and_weak_answers_fail(self):
        d=sample(['YU','yU','Y-'],['YU','YU','Yu'])
        self.assertEqual(d['support'],{'both':4,'other':1,'neither':1})
        self.assertEqual(d['updates_unknown'],{'both':1,'neither':1})
        self.assertEqual(d['events'],{'other':1})
        self.assertEqual(d['alert'],{'candidate':1})

if __name__=='__main__':unittest.main()
