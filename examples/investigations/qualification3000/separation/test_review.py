from copy import deepcopy
from unittest import TestCase
from tempfile import TemporaryDirectory
from contextlib import redirect_stdout
from io import StringIO
from check_summary import verify
from register import aliases,screen,load
from split import read, HERE, save, clear, check
from review import matrix
from pathlib import Path

class ReserveChecks(TestCase):
    def setUp(self):
        self.data=[read(HERE/'data'/n) for n in ('review.json','sensitivity.json','register.json')]

    def test_totals(self):
        with redirect_stdout(StringIO()):verify(*self.data)

    def test_unchanged_ledger(self):
        for pos,name in [(0,'remaining'),(0,'reopened'),(0,'opening_unchanged'),(1,'both_clear'),
                         (1,'flagged'),(2,'full'),(2,'partial'),(2,'attempts')]:
            with self.subTest(name=name),self.assertRaises(ValueError):
                rows=deepcopy(self.data)
                rows[pos][name]+=1
                verify(*rows)

    def test_no_lost_pair_or_invented_credit(self):
        for pos,outer,k in [(0,'pairs','retained_cautions'),(0,'provisional','issues'),
                            (1,'joint','agreement'),(2,'disposition','standing')]:
            with self.subTest(name=k),self.assertRaises(ValueError):
                rows=deepcopy(self.data)
                rows[pos][outer][k]+=1
                verify(*rows)

    def test_degenerate_kappa(self):
        self.assertIsNone(matrix([('X','X')])['kappa'])
        self.assertEqual(matrix([('X','A'),('A','X')])['kappa'],-1)

    def test_unresolved_not_outside(self):
        self.assertFalse(clear(['X','unsure']))
        self.assertFalse(clear(['B','certain']))
        self.assertTrue(clear(['X','certain']))

    def test_record_format(self):
        with TemporaryDirectory() as d:
            f=Path(d)
            token='000000000000'
            (f/'accounts.txt').write_text('## '+token+'\n')
            for line in ['','bad','|X|yes|short','|other|certain|testing these examples']:
                (f/'decisions.txt').write_text(token+line)
                with self.assertRaises(ValueError):check(f)

    def test_no_reuse(self):
        p=dict(org='example A',mechanism='file transfer',alert='file absent',
               sources={'B':{'text':'observed'},'C':{'text':'recorded'}},updates=[
               dict(id='U',withdraws='B',text='new evidence'),dict(id='V',withdraws='C',text='more evidence')],
               claims=[dict(key=[dict(answer='y',sources=['B']),dict(answer='u',sources=['U']),dict(answer='u',sources=['V'])])])
        known=aliases(p)
        changed={**p,'org':'example B','alert':'FILE ABSENT!'}
        self.assertEqual(screen(changed,dict(used=known))['action'],'hold')
        for key,rows in known.items():
            db={k:[] for k in known}
            db[key]=rows
            self.assertEqual(screen(p,dict(used=db))['exact'],[key])
        empty=screen(p,dict(used={k:[] for k in known}))
        self.assertEqual(empty['action'],'review')
        self.assertFalse(empty['admitted'])

    def test_history_pin(self):
        with TemporaryDirectory() as d:
            f=Path(d)/'history.json'
            save(f,b'{}',True)
            with self.assertRaises(FileExistsError):save(f,b'{}',True)
            with self.assertRaises(ValueError):load(f)
