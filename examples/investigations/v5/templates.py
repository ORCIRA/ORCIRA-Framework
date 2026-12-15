"""Compile question text and bindings while preserving the draft.4 graph and identities."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG = HERE / 'templates.json'
PARENT = HERE.parent / 'blind/shared/core.definition.json'
PIN = 'f7786cf3c612024599a1716d52095460f942eb30cdceeaa8a794f977efaf9314'
SLOT = '{facet}'


def _unique(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f'Duplicate catalog key: {name}')
        result[name] = value
    return result


def load_catalog(path=CATALOG):
    return json.loads(Path(path).read_bytes(), object_pairs_hook=_unique)


def _keys(row, expected, name):
    if not isinstance(row, dict) or set(row) != set(expected):
        raise ValueError(f'{name} must contain exactly {sorted(expected)}')


def _text(value, name):
    if not isinstance(value, str) or not value.strip() or '{' in value or '}' in value:
        raise ValueError(f'{name} must be nonempty literal text')


def _validate(catalog):
    _keys(catalog, ('contexts', 'rubrics', 'bodies', 'shapes', 'assignments'), 'catalog')
    for group, table in catalog.items():
        if not isinstance(table, dict) or not table:
            raise ValueError(f'Expected a nonempty {group} table')
        for name in table:
            _text(name, group)
    for name, context in catalog['contexts'].items():
        _keys(context, ('propositionSuffix', 'applicabilityCriteria', 'evidenceRequirements'), name)
        if context['propositionSuffix'] != '':
            _text(context['propositionSuffix'], name)
        _text(context['applicabilityCriteria'], name)
        evidence = context['evidenceRequirements']
        if not isinstance(evidence, list) or not evidence:
            raise ValueError(f'{name} needs evidence requirements')
        for text in evidence:
            _text(text, name)
    for name, rubric in catalog['rubrics'].items():
        _keys(rubric, ('yes', 'no', 'unknown'), name)
        for text in rubric.values():
            _text(text, name)
    for name, fields in catalog['shapes'].items():
        if not isinstance(fields, list) or 'subject' not in fields or 'window' not in fields:
            raise ValueError(f'{name} needs an ordered list including subject and window')
        for field in fields:
            _text(field, name)
        if len(fields) != len(set(fields)):
            raise ValueError(f'{name} repeats a binding')
    for name, body in catalog['bodies'].items():
        _keys(body, ('prompt', 'context', 'rubric'), name)
        if not isinstance(body['prompt'], str):
            raise ValueError(f'{name} needs a prompt')
        _text(body['prompt'].replace(SLOT, 'facet'), name)
    for key, row in catalog['assignments'].items():
        if not isinstance(row, dict) or not isinstance(row.get('body'), str) or row['body'] not in catalog['bodies']:
            raise ValueError(f'{key} needs a known body')
        needs_facet = SLOT in catalog['bodies'][row['body']]['prompt']
        _keys(row, ('body', 'shape', 'facet') if needs_facet else ('body', 'shape'), key)
        if needs_facet:
            _text(row['facet'], key)
    for source, field, target in [('assignments', 'body', 'bodies'), ('assignments', 'shape', 'shapes'),
                                  ('bodies', 'context', 'contexts'), ('bodies', 'rubric', 'rubrics')]:
        used = set()
        for key, row in catalog[source].items():
            _text(row[field], f'{key}.{field}')
            used.add(row[field])
        different = used.symmetric_difference(catalog[target])
        if different:
            raise ValueError(f'Unknown or unused {target}: {sorted(different)}')


def _parameters(fields):
    # Keep the declared order, including the position of subject.
    return {field: (dict(type='timeContext', required=True, bindsTo='timeContext')
                    if field == 'window' else
                    dict(type='URI', required=True, bindsTo='subject:' + field))
            for field in fields}


def expand(parent, catalog=None):
    """Return an independent definition. The parent supplies only IDs and metadata per question."""
    if parent['version'] != '4.0.0-draft.4':
        raise ValueError('Expected the draft.4 parent')
    catalog = load_catalog() if catalog is None else catalog
    _validate(catalog)
    rows = catalog['assignments']
    originals = parent['questions']
    keys = [q['metadata']['displayId'] for q in originals]
    if len(set(keys)) != len(keys) or set(rows) != set(keys):
        raise ValueError('Expected exactly one assignment for each display ID')
    if len({q['id'] for q in originals}) != len(keys):
        raise ValueError('Duplicate question ID')
    questions = []
    for key, original in zip(keys, originals, strict=True):
        row = rows[key]
        body = catalog['bodies'][row['body']]
        context = catalog['contexts'][body['context']]
        prompt = body['prompt'].replace(SLOT, row.get('facet', ''))
        questions.append(dict(
            id=original['id'], prompt=prompt, proposition=prompt + context['propositionSuffix'],
            parameters=_parameters(catalog['shapes'][row['shape']]),
            applicabilityCriteria=context['applicabilityCriteria'],
            assessmentCriteria=catalog['rubrics'][body['rubric']].copy(),
            evidenceRequirements=context['evidenceRequirements'].copy(),
            metadata=deepcopy(original['metadata'])))
    return {name: questions if name == 'questions' else deepcopy(value)
            for name, value in parent.items()}


def encoded(definition):
    return (json.dumps(definition, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8')


def check(parent_path=PARENT, catalog=None):
    """Check the frozen migration. Author edits deliberately fail this comparison."""
    raw = Path(parent_path).read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError('Unexpected draft.4 bytes')
    catalog = load_catalog() if catalog is None else catalog
    parent = json.loads(raw)
    result = expand(parent, catalog)
    rebuilt = encoded(result)
    if rebuilt != raw:
        changed = [q['metadata']['displayId'] for q, prior in
                   zip(result['questions'], parent['questions'], strict=True) if encoded(q) != encoded(prior)]
        raise ValueError(f'Expansion differs from draft.4. Changed questions: {changed}')
    return dict(questions=len(result['questions']), bodies=len(catalog['bodies']),
                shapes=len(catalog['shapes']), rubrics=len(catalog['rubrics']),
                interpolated=sum('facet' in row for row in catalog['assignments'].values()),
                bytes=len(rebuilt), sha256=sha256(rebuilt).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', required=True, help='Compare with draft.4 byte for byte')
    parser.add_argument('--parent', type=Path, default=PARENT)
    print(json.dumps(check(parser.parse_args().parent), indent=2))
