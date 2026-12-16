"""Migration and editing checks. Run directly from the framework checkout."""
from hashlib import sha256
import json
import unittest

import templates


class Templates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = templates.PARENT.read_bytes()
        cls.parent = json.loads(cls.raw)

    def setUp(self):
        self.catalog = templates.load_catalog()

    def test_reconstructs_every_byte_without_reading_parent_bodies(self):
        proof = templates.check(templates.PARENT, self.catalog)
        self.assertEqual((proof['questions'], proof['bodies'], proof['shapes'],
                          proof['rubrics'], proof['interpolated']), (607, 127, 42, 66, 341))
        stripped = dict(self.parent, questions=[dict(id=q['id'], metadata=q['metadata'])
                                                for q in self.parent['questions']])
        # Assignment table order is irrelevant. Parameter order and graph order are retained.
        self.catalog['assignments'] = dict(reversed(self.catalog['assignments'].items()))
        result = templates.expand(stripped, self.catalog)
        self.assertEqual(templates.encoded(result), self.raw)

    def test_catalog_partitions_match_the_original_source(self):
        ref = self.parent['metadata']['sources']['criteria']
        raw = (templates.PARENT.parents[4] / ref['path']).read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), ref['sha256'])
        cards = json.loads(raw)
        bodies, shapes = {}, {}
        historical = 0
        for q in self.parent['questions']:
            key = q['metadata']['displayId']
            card = cards['nodes'].get(key, {})
            row = self.catalog['assignments'][key]
            body = {k: v for k, v in q.items() if k not in ('id', 'parameters', 'metadata')}
            if card:
                self.assertEqual(q['assessmentCriteria'], cards['rules'][card['rule']], key)
                self.assertEqual(row['shape'], card['domain'], key)
            facet = card.get('sourceFacet')
            if card.get('sourceFacetRole') == 'historical-source-label-only':
                historical += 1
                self.assertNotIn('facet', row, key)
            if facet and facet in q['prompt']:
                self.assertEqual(row['facet'], facet, key)
                for field in ('prompt', 'proposition'):
                    body[field] = body[field].replace(facet, '{facet}')
            else:
                self.assertNotIn('facet', row, key)
            for table, name, value in [(bodies, row['body'], body), (shapes, row['shape'], q['parameters'])]:
                data = templates.encoded(value)
                self.assertEqual(table.setdefault(name, data), data, key)
        self.assertEqual((len(set(bodies.values())), len(set(shapes.values())), historical), (127, 42, 63))

    def test_body_edit_only_affects_its_assignments(self):
        body = self.catalog['bodies']['restored-event-match']
        body['prompt'] = 'Review {facet}?'
        result = templates.expand(self.parent, self.catalog)
        changed = 0
        for q, prior in zip(result['questions'], self.parent['questions'], strict=True):
            row = self.catalog['assignments'][q['metadata']['displayId']]
            if row['body'] == 'restored-event-match':
                changed += 1
                prompt = 'Review ' + row['facet'] + '?'
                suffix = self.catalog['contexts'][body['context']]['propositionSuffix']
                self.assertEqual(q, dict(prior, prompt=prompt, proposition=prompt + suffix))
            else:
                self.assertEqual(q, prior)
        self.assertEqual(changed, 57)
        with self.assertRaisesRegex(ValueError, 'Q15'):
            templates.check(templates.PARENT, self.catalog)

    def test_no_aliasing_across_questions_catalog_or_parent(self):
        result = templates.expand(self.parent, self.catalog)
        first = result['questions'][0]
        first['metadata']['source']['references'].clear()
        first['assessmentCriteria']['yes'] = 'Edited'
        first['parameters']['principalId']['required'] = False
        first['evidenceRequirements'].clear()
        result['transitions'].clear()
        self.assertEqual(result['questions'][1:], self.parent['questions'][1:])
        self.assertEqual(self.catalog, templates.load_catalog())
        self.assertEqual(templates.encoded(self.parent), self.raw)

    def test_swapped_bindings_are_visible_in_byte_comparison(self):
        fields = self.catalog['shapes']['Identity']
        fields[0], fields[1] = fields[1], fields[0]
        result = templates.expand(self.parent, self.catalog)
        self.assertEqual(result, self.parent)
        self.assertNotEqual(templates.encoded(result), self.raw)
        with self.assertRaisesRegex(ValueError, 'Q1'):
            templates.check(templates.PARENT, self.catalog)

    def test_invalid_edits_fail_before_compilation(self):
        for change in (
            lambda c: c['assignments'].pop('Q1'),
            lambda c: c['assignments']['Q15'].pop('facet'),
            lambda c: c['assignments']['Q542'].update(facet='historical label'),
            lambda c: c['assignments']['Q1'].update(body='absent'),
            lambda c: c['assignments']['Q1'].update(shape='absent'),
            lambda c: c['assignments']['Q1'].update(shape=['Identity']),
            lambda c: c['shapes']['Identity'].append('principalId'),
            lambda c: c['bodies']['history'].update(prompt='Unknown {slot}'),
            lambda c: c['rubrics']['primary-match'].pop('unknown'),
        ):
            catalog = templates.load_catalog()
            change(catalog)
            with self.subTest(line=change.__code__.co_firstlineno), self.assertRaises(ValueError):
                templates.expand(self.parent, catalog)


if __name__ == '__main__':
    unittest.main()
