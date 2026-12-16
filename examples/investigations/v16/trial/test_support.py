import unittest
from support import check_support

def row(answer='y',refs='',uses=(),parent=0):
    return dict(a=answer,refs=refs,uses=uses,parent=parent)

class Proof(unittest.TestCase):
    def test_alert_is_not_a_source(self):
        s={1:row(),2:row('n'),3:row('u'),4:row(parent=1,refs='B')}
        self.assertEqual(check_support(s,'AB'),{1:'no_citation',2:'no_citation'})

    def test_unresolved_without_sources_cannot_create_a_proof(self):
        s={1:row('u'),2:row(uses=[1]),3:row(refs='B',uses=[1])}
        self.assertEqual(check_support(s,'B'),{2:'no_citation'})

    def test_link_is_not_evidence(self):
        s={1:row(refs='B'),2:row(parent=1),3:row(uses=[1])}
        self.assertEqual(check_support(s,'B'),{2:'no_citation'})

    def test_recheck_the_actual_dependents(self):
        s={1:row(),2:row(refs='B',uses=[1]),3:row(uses=[2]),4:row(refs='C')}
        self.assertEqual(check_support(s,'BC'),{1:'no_citation',2:'dependency',3:'dependency'})
        s[1]=row(refs='D')
        self.assertEqual(check_support(s,'BCD'),{})
        self.assertEqual(check_support(s,'BC'),{1:'retired',2:'dependency',3:'dependency'})

if __name__=='__main__':unittest.main()
