"""Synthetic boundaries for the compact route reader."""
import unittest
from score import audit

def visit(q,p=0,a='yes',deps=(),refs=('E1',)):
    return {'q':q,'from':p,'a':a,'refs':list(refs),'deps':list(deps)}

class Trial(unittest.TestCase):
    def flags(self,*steps):return audit(steps,len(steps),{'E1'})[0]

    def test_direction(self):
        self.assertFalse(self.flags(visit('Q1'),visit('Q8',1)))
        self.assertIn('No arrow for this answer',self.flags(visit('Q1',a='no'),visit('Q4',1)))
        self.assertIn('No arrow for this answer',self.flags(visit('Q1'),visit('Q8',1),visit('Q1',2)))

    def test_entry(self):
        self.assertIn('Unavailable entry',self.flags(visit('Q8')))
        self.assertFalse(self.flags(visit('Q2'),visit('Q81',deps=[1])))
        for invalid in [visit('Q1'),visit('Q2',a='unknown')]:
            self.assertTrue(self.flags(invalid,visit('Q81',deps=[1])))

    def test_match(self):
        start=[visit('Q1'),visit('Q8',1)]
        self.assertFalse(self.flags(*start,visit('Q150',2)))
        self.assertFalse(self.flags(*start,visit('Q150',1,deps=[2])))
        self.assertTrue(self.flags(*start,visit('Q150',1)))
        self.assertTrue(self.flags(visit('Q1'),visit('Q8',1,'unknown'),visit('Q150',1,deps=[2])))

    def test_references(self):
        for step in [visit('Q1',refs=[]),visit('Q1',refs=['E2']),visit('Q1',1),visit('Q1',deps=[1]),visit('absent')]:
            self.assertTrue(self.flags(step))

if __name__=='__main__':unittest.main()
