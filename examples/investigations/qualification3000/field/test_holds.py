"""Synthetic counterexamples for accepting an alternative proof and resolving a disputed origin."""
from unittest import TestCase
from holds import verdict
from field import closure
from roster import reserve_check

class TestRulings(TestCase):
    def test_alternative_without_joining_incomplete_support(self):
        ruling=dict(proposal={'shared':[['y','BC']]},proofs=[dict(option=['y','BC'],votes='mm')])
        key=dict(answer='y',sources=['A'])
        self.assertEqual(verdict(key,ruling,dict(answer='y',sources='BC')),'unchanged')
        for piece in ['B','C','ABC','A']:
            self.assertEqual(verdict(key,ruling,dict(answer='y',sources=piece)),'open')
        self.assertEqual(verdict(key,ruling,dict(answer='h',sources='BC')),'ambiguous')
        self.assertEqual(verdict(dict(answer='u'),ruling,dict(answer='y',sources='BC')),'proposed_amendment')
        ruling['proofs'][0]['votes']='mw'
        with self.assertRaises(ValueError):verdict(key,ruling,dict(answer='y',sources='BC'))

    def test_reserve_cannot_reuse_development_events_or_providers(self):
        dims=['event','organization','template','provider','family','exhibit_set']
        def ids(offset):return {k:f'{offset+i:064x}' for i,k in enumerate(dims)}
        development=ids(1)
        self.assertEqual(reserve_check([development],[ids(10)]),1)
        for k in dims:
            with self.assertRaises(ValueError):reserve_check([development],[dict(ids(10),**{k:development[k]})])
        with self.assertRaises(ValueError):reserve_check([development],[ids(10)],final=True)

    def test_revisit_tracks_evidence_not_the_navigation_parent(self):
        rows={1:dict(refs='A',uses=[]),2:dict(refs='B',uses=[1]),3:dict(refs='B',uses=[],parent=1),
              4:dict(refs='C',uses=[2])}
        self.assertEqual(closure(rows,'A'),{1,2,4})
