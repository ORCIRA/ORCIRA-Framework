# Editing the investigation questions

[templates.json](templates.json) is the editable source of the 607 question bodies and parameter lists. [templates.py](templates.py) takes question IDs, metadata, order and the rest of the graph from [draft.4](../blind/shared/core.definition.json). It can rebuild the definition even if each input question contains only its ID and metadata.

## Make a change

Look up the display ID in `assignments`. For example, Q15 uses the `restored-event-match` body, the `Identity` shape and the facet `process ancestry`.

- Edit a prompt in `bodies` to revise every assignment using it. The example body has 57 assignments. To revise only Q15, copy its body under a new name, edit the copy and change Q15’s body reference.
- Use `{facet}` only in a prompt that needs a supplied facet. Only 341 prompts interpolate it. The compiler never inserts a historical label into a question.
- Each body references a `rubric` with yes, no and unknown criteria and a `context` with applicability, evidence requirements and the literal suffix appended to the prompt to form the proposition. Inspect all references before editing shared text.
- A shape is an ordered list of binding names. Keep `subject` and `window` in their intended positions. Each name binds a required subject URI except `window`, which binds the required time context.

From the v5 directory, preview an edit in memory with Python.

```python
import json
import templates

parent = json.loads(templates.PARENT.read_bytes())
catalog = templates.load_catalog()
catalog['bodies']['restored-event-match']['prompt'] = 'Review {facet}?'
preview = templates.expand(parent, catalog)
print([q['metadata']['displayId'] for q, old in zip(preview['questions'], parent['questions'])
       if q != old])
```

The compiler preserves the parent’s version and source metadata. Review any changed claims, references, bindings and dependent routes before assigning a new version. Never overwrite the frozen parent. Sharing a template does not make answers, records or routes interchangeable.

## Verify the original migration

From the framework root run both checks.

```sh
python3 -B examples/investigations/v5/templates.py --check
python3 -B examples/investigations/v5/test_templates.py
```

The first command checks the parent digest, compiles the catalog and compares every byte, including binding order and the final newline. A deliberate change that affects the output fails this baseline check and lists changed question IDs. The tests independently compare the 127 bodies and 42 shapes with the original questions and source cards, exercise an author edit and reject missing or invalid assignments.
