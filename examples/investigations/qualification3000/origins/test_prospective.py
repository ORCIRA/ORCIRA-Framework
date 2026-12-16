from gate12 import *
from test_gate import candidate,run_record,increment,project
from copy import deepcopy
import unittest

class Prospective(unittest.TestCase):
    def setUp(self):
        self.first=[candidate(i,100) for i in range(100)]
        self.reserve=[project(candidate(i,3000)) for i in range(2500,3000)]
        self.ledger=dict(applications=self.first,attempts=[],development=[])
    def initial(self):
        plan=dict(increments={'100':increment(self.first)},reserve=self.reserve,development=commit([]))
        return plan,commit(plan)
    def test_original_false_clearance(self):
        for rows,key in ((self.first,'template'),(self.reserve,'template'),(self.first,'alert')):
            prev=rows[0][key]
            rows[0][key]=rows[1][key]
            plan,pin=self.initial()
            self.assertEqual(validate_ledger(self.ledger,plan,pin)['state'],'frozen')
            self.assertRaisesRegex(ValueError,'repeated '+key,prospective,self.ledger,[(plan,pin)])
            rows[0][key]=prev
    def test_alias_position(self):
        self.first[25]['template'].append(self.first[0]['template'][0])
        self.assertRaisesRegex(ValueError,'repeated template',prospective,self.ledger,[self.initial()])
    def test_same_family_different_event(self):
        self.first[2]['family']=self.first[0]['family']+self.first[1]['family']
        self.assertTrue(prospective(self.ledger,[self.initial()])['distinct_alerts_and_scenarios'])
    def test_mirror(self):
        rows=[candidate(i,3000) for i in range(2500,3000)]
        self.assertEqual(self.reserve,[project(i) for i in rows])
        # Test the complete ledger at every increment. No reports or credit.
        plans=[deepcopy(self.initial())]
        self.ledger['applications']=list(self.first)
        for stage,records in [(500,[candidate(i,500) for i in range(100,500)]),
            (2500,[candidate(i,2500) for i in range(500,2500)]),(3000,rows)]:
            self.ledger['applications'].extend(records)
            plan=deepcopy(plans[-1][0])
            plan['increments'][str(stage)]=increment(records)
            plans.append((plan,commit(plan)))
            x=prospective(self.ledger,plans)
            self.assertEqual(x['counts']['attempted'],0)
            self.assertEqual(x['counts']['registered'],stage)
        self.assertRaisesRegex(ValueError,'incomplete plan history',prospective,self.ledger,plans[1:])
    def test_history_changed_even_with_correct_new_pin(self):
        first,pin=self.initial()
        second=deepcopy(first)
        second['increments']['500']=increment([candidate(i,500) for i in range(100,500)])
        for field in ['reserve','conditions','development']:
            edit=deepcopy(second)
            if field=='reserve':edit['reserve'][0]['key']=commit('new')
            elif field=='conditions':edit['increments']['100']['conditions']['tool_access']=commit('new')
            else:edit['development']=commit('changed')
            self.assertRaisesRegex(ValueError,'prior plan changed',verify_chain,[(first,pin),(edit,commit(edit))])
    def test_gates_before_grading(self):
        self.first[5]['template']=self.first[9]['template']
        self.assertRaisesRegex(ValueError,'repeated template',graded,self.ledger,[self.initial()],100,{})
    def test_absent_or_invalid_pin(self):
        self.assertRaisesRegex(ValueError,'plan required',prospective,self.ledger,[])
        self.assertRaisesRegex(ValueError,'pin',prospective,self.ledger,[(self.initial()[0],commit('other'))])
