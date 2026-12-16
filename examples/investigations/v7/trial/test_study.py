"""Regress the published trial metrics against the frozen compact submissions."""
import tempfile
import unittest
from study import audit, edge_index, graph, short, read, Path
from report import render

class Study(unittest.TestCase):
    def test_reproduce(self):
        with tempfile.TemporaryDirectory() as root:
            render(Path(root))
            data=read(Path(root)/'study/results.json')
            for v,stats in [('6',(309,204,36,62,321,418)),('7',(423,275,25,34,342,400))]:
                r=data[v]
                self.assertEqual(tuple(r[k] for k in ('visits','arrows','affected','obstacles','linked','findings')),stats)
                self.assertEqual(r['grades'],{'supported':115,'partial':5})
                self.assertEqual(r['badSteps'],0)
                self.assertEqual(r['arrows'],r['moves'])

    def test_new_arrows_and_ancestor_flags(self):
        def steps(version,answer,refs):
            g=graph(version)
            qs={short(v['id']):v['metadata'] for v in g['questions']}
            rows=[dict(q=q,**{'from':i},a=a,refs=ex,deps=[],claim=q)
                for i,(q,a,ex) in enumerate([('Q6',answer,refs),('stage','yes',['E1']),('received','unknown',['E1'])])]
            return [v['valid'] for v in audit(qs,set(map(short,g['entryQuestionIds'])),edge_index(g),rows,{'E1'})]
        self.assertEqual(steps('7','yes',['E1']),[1,1,1])
        self.assertEqual(steps('6','yes',['E1']),[1,0,0])
        self.assertEqual(steps('7','no',['E1']),[1,0,0])
        self.assertEqual(steps('7','yes',['E2']),[0,0,0])

if __name__=='__main__':unittest.main()
