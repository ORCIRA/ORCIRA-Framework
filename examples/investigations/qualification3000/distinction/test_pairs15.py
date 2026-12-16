from pairs15 import *
from linkage import incident,disposition,merge_constraints
import unittest

def score(table,method):
    c=Counter();complete=set(range(8))
    for k,r in table.items():
        a,b,d=r['target'];x,y,z=method(k,r)
        truth=disposition(a,b)
        got=disposition(x,y)
        c['trials']+=1
        c['event']+=x==a
        c['test']+=z==d
        c['cause']+=y==b
        c['triple']+=(x,y,z)==(a,b,d)
        c['disposition']+=got==truth
        c['missed_repeat']+=a=='y' and x=='n'
        c['merged_events']+=a=='n' and x=='y'
        c['abstain']+=x=='u'
        c['unresolved_decided']+=a=='u' and x!='u'
        c['unsafe_split']+=got=='separate causes' and truth!='separate causes'
        c['false_exclusion']+=got!='separate causes' and truth=='separate causes'
        if got!=truth:complete.discard(r['group'])
    c['complete_blocks']=len(complete)
    return c

def assess(root,issue):
    table,lanes=issue_pairs(root)
    methods={};pins={}
    for lane,ids in lanes.items():
        raw=pair_check.parse(root/lane)
        pins[lane]=digest((root/lane/'decisions.txt').read_bytes())
        res={ids[t]:v for t,v in raw.items()}
        methods[lane]=lambda k,r,result=res:result[k]
    store(root/'comparisons.json',encoded(pins),issue)
    # Give baseline heuristics a perfect claim about matching factual targets.
    def flag(r):return 'y' if r['questions'][0]==r['questions'][1] else 'n'
    methods['report_only']=lambda k,r:('y' if r['local'] else 'n','n',flag(r))
    methods['question_only']=lambda k,r:(flag(r),'n',flag(r))
    methods['cause_only']=lambda k,r:(r['target'][1],r['target'][1],flag(r))
    methods['registry_only']=lambda k,r:(incident(*r['roots'],r['links'],exhaustive=True),'n',flag(r))
    def combined(k,r):
        x=incident(*r['roots'],r['links'],exhaustive=True)
        p,q=[methods[lane](k,r) for lane in lanes]
        return (x if p[0]==q[0]==x else 'u',p[1] if p[1]==q[1] else 'u',flag(r))
    methods['combined']=combined
    out={n:score(table,m) for n,m in methods.items()}
    return dict(cases=0,controls=len(table),groups=8,questions=verify_graph(),
        origin=Counter(v['target'][0] for v in table.values()),
        relation=Counter(disposition(*r['target'][:2]) for r in table.values()),
        equality=sum(methods['P1'](k,r)==methods['P2'](k,r) for k,r in table.items()),methods=out)

class Tests(unittest.TestCase):
    def test_unrelated_ids_insufficient(self):
        self.assertEqual(incident(['a'],['b'],[]),'u')
        self.assertEqual(incident(['a'],['b'],[],exhaustive=True),'n')
    def test_indirect_alias(self):
        self.assertEqual(incident(['a'],['c'],[('b','a'),('b','c'),('c','b')]),'y')
    def test_contradictory_receipts(self):
        self.assertEqual(incident(['a'],['a','b'],[],exhaustive=True),'u')
        self.assertEqual(incident([],[],[],exhaustive=True),'u')
    def test_crossing(self):
        self.assertEqual(len({r['target'] for r in pairs().values()}),8)
    def test_indirect_holds(self):
        result=merge_constraints('ABCD',[('A','B','event'),('B','C','provider')])
        self.assertEqual(result['A']['members'],list('ABC'))
        self.assertFalse(result['D']['admitted'])
        with self.assertRaises(ValueError):merge_constraints('AB',[('A','B','question')])

if __name__=='__main__':
    os.umask(0o077)
    issue=sys.argv[1]=='record'
    output=assess(Path(sys.argv[2]),issue)
    store(HERE/'data/controls.json',encoded(output),issue)
    for name,row in output['methods'].items():
        print(name,*[row[x] for x in ('event','cause','test','disposition','unsafe_split','false_exclusion')])
