from update15 import *
import unittest
from unittest.mock import patch
import audit15

class Tests(unittest.TestCase):
    def test_unanimous(self):
        x=['X','certain']
        self.assertEqual(verdict([x]*4),'outside')
        self.assertEqual(verdict([x,x,x,['X','unsure']]),'pending')
        with self.assertRaises(ValueError):verdict([x]*3)
    def test_secondary_question(self):
        self.assertEqual(verdict([['C','certain'],['CE','certain'],['X','certain'],['X','certain']]),'protected')
    def test_exclusions(self):
        for reason in ('origin','evidence','omission','unknown','controls'):
            self.assertEqual(next_status('outside',[reason]),'reopened')
        self.assertEqual(next_status('pending',[]),'pending')
        self.assertEqual(next_status('protected',[]),'reopened')
    def test_peer_hold(self):
        votes={1:{'a':['template',['b']],'b':['distinct',[]]},2:{k:['distinct',[]] for k in 'ab'}}
        data=dict(related={'a':[],'b':[]},aliases={})
        with patch.object(old,'conflicts',return_value={}):
            flags,edges,_=implicated(['a','b'],{},None,data,votes)
        self.assertEqual(flags,{'a','b'})
        self.assertEqual(edges,[('a','b')])
    def test_historical_alias(self):
        votes={1:{'a':['uncertain',['H']]},2:{'a':['distinct',[]]}}
        data=dict(related={'a':[]},aliases={'H':'archived'})
        with patch.object(old,'conflicts',return_value={'a':{'other'}}):
            flags,edges,_=implicated(['a'],{},None,data,votes)
        self.assertEqual(flags,{'a','archived','other'})
    def test_zero_support(self):
        self.assertEqual(interval([(0,0)]*8)['undefined'],10000)
        self.assertEqual(interval([(5,10)]*8)['low'],.5)
    def test_locked_adapters(self):
        self.assertIsNot(reading,old.reading)
        self.assertIs(old.reading.__globals__['authored'],old.authored)
        self.assertIs(reading.__globals__['authored'],selected)
        with self.assertRaises(ValueError):reuse(old.reading,unrelated=None)
    def test_restore_is_not_allowed(self):
        x=audit15.read('intake')
        x['qualification']['admitted']=1
        with self.assertRaises(ValueError):audit15.validate(x)
    def test_wrong_population(self):
        x=audit15.read('intake')
        x['discovery']['n']=80
        with self.assertRaises(ValueError):audit15.validate(x)
