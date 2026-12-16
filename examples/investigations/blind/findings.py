"""Small reference checks for supplied judgments, separate from route validity."""
from collections.abc import Mapping


def known_dispositions(required, snapshot):
    """Check known dispositions in an inspectable snapshot, never infer event truth.

    Pass None for an uninspectable snapshot or unknown population. Pass an explicit
    unknown member result for a disputed or inconclusive underlying finding.
    """
    if required is None or snapshot is None:
        return 'unknown'
    members = list(required)
    if not members or not isinstance(snapshot, Mapping):
        return 'unknown'
    if any(not isinstance(k,str) or not k.strip() for k in members):
        raise ValueError('Use named population members')
    if len(set(members)) != len(members):
        raise ValueError('Resolve duplicate population entries before assessment')
    if any(v not in ('yes','no','unknown') for v in snapshot.values()):
        raise ValueError('A disposition must be yes, no or unknown')
    return 'yes' if all(snapshot.get(k) in ('yes','no') for k in members) else 'no'


def event_link(question):
    """A matching record or provenance check alone cannot be a final event finding."""
    record_rules = {'primary-match','independent-match','restored-event-match',
                    'primary-validation','independent-validation','restored-provenance',
                    'restored-corroboration'}
    return not any(r.get('rule') in record_rules
                   for r in question['metadata']['source'].get('references',[]))


def review(question, linked, path_concern):
    if not linked:
        return 'missing or mismatched finding'
    if not event_link(question):
        return 'record or provenance only'
    return path_concern
