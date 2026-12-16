"""Reconcile one bounded population against one question at a fixed scope.

Use stable, fully qualified member IDs (e.g. recipient, client, session, file
version or recovery output). The caller assesses observations, including the
basis for a negative answer, and identifies the original source of any copy.
This function accounts for those assertions. It cannot verify a receipt,
infer source independence, or establish coverage outside the supplied scope.
"""

_FIELDS = {'id', 'member', 'outcome', 'origin', 'reference'}
_OUTCOMES = ('yes', 'no', 'unknown')


def _identifier(value):
    return isinstance(value, str) and bool(value) and value == value.strip()


def _source_groups(history):
    """Group active observation IDs linked by origin or reference, even via revisions."""
    # Each origin and reference is a vertex. A record connects the two.
    links = {}
    for item in history:
        origin = ('origin', item['origin'])
        reference = ('reference', item['reference'])
        links.setdefault(origin, set()).add(reference)
        links.setdefault(reference, set()).add(origin)

    groups = []
    assigned = {}
    for item in history:
        if 'supersededBy' in item:
            continue
        origin = ('origin', item['origin'])
        if origin not in assigned:
            group = []
            groups.append(group)
            pending = [origin]
            while pending:
                key = pending.pop()
                if key not in assigned:
                    assigned[key] = group
                    pending.extend(links[key])
        assigned[origin].append(item['id'])
    return groups


def _row(member, history):
    current = [item for item in history if 'supersededBy' not in item]
    known = {item['outcome'] for item in current} - {'unknown'}
    limitations = []
    if not current:
        limitations.append('No observation for this member.')
    elif any(item['outcome'] == 'unknown' for item in current):
        limitations.append('At least one observation is inconclusive.')
    if len(known) > 1:
        limitations.append('Active observations disagree. Neither answer takes precedence.')
    groups = _source_groups(history)
    if len(groups) < len(current):
        limitations.append('Some observations share an origin or reference.')
    return {
        'member': member,
        'outcome': next(iter(known)) if len(known) == 1 else 'unknown',
        'conflict': len(known) > 1,
        'references': list(dict.fromkeys(item['reference'] for item in current)),
        'limitations': limitations,
        'source_groups': groups,
        'observations': history,
    }


def reconcile(members, observations, complete):
    """Return per-member outcomes and an overall answer to 'is accounting complete?'

    The complete flag describes only the bounded source population. An active
    yes/no conflict makes accounting fail ('no') even if coverage is incomplete.
    Missing coverage, an empty manifest or an unresolved member gives 'unknown'.
    A fully accounted manifest can contain both positive and negative outcomes.

    Each observation has string id, member, outcome, origin, reference and
    optionally supersedes naming one active earlier observation for that member.
    Explicit revisions preserve history. Unknown evidence cannot negate a finding.
    References and source_groups describe active records only. Group membership
    identifies known overlaps, never proof of independence. Invalid inputs raise
    ValueError. Neither input list is modified.
    """
    if not isinstance(members, list) or not all(map(_identifier, members)):
        raise ValueError('members must be a list of nonempty, unpadded IDs')
    histories = {member: [] for member in members}
    if len(histories) != len(members):
        raise ValueError('duplicate member ID')
    if not isinstance(observations, list) or not isinstance(complete, bool):
        raise ValueError('expected an observation list and boolean coverage flag')

    seen = {}
    active = set()
    for item in observations:
        if (not isinstance(item, dict) or not _FIELDS <= item.keys() <= _FIELDS | {'supersedes'}
                or not all(map(_identifier, item.values())) or item['outcome'] not in _OUTCOMES):
            raise ValueError('invalid observation')
        member = item['member']
        if member not in histories:
            raise ValueError('observation outside the declared population')
        if item['id'] in seen:
            raise ValueError('duplicate observation ID')
        if 'supersedes' in item:
            prior = seen.get(item['supersedes'])
            if not prior or prior['member'] != member or 'supersededBy' in prior:
                raise ValueError('revision must name an earlier active observation for this member')
            prior['supersededBy'] = item['id']
            active.remove((member, prior['origin'], prior['reference'], prior['outcome']))
        key = (member, item['origin'], item['reference'], item['outcome'])
        if key in active:
            raise ValueError('duplicate active observation under another ID')
        active.add(key)
        seen[item['id']] = dict(item)
        histories[member].append(seen[item['id']])

    rows = [_row(member, history) for member, history in histories.items()]
    counts = dict.fromkeys(_OUTCOMES, 0)
    conflicts = []
    for row in rows:
        counts[row['outcome']] += 1
        if row['conflict']:
            conflicts.append(row['member'])
    outcome = 'unknown'
    if conflicts:
        outcome = 'no'
    elif complete and rows and not counts['unknown']:
        outcome = 'yes'
    return {'counts': counts, 'outcome': outcome, 'rows': rows,
            'complete': complete, 'conflicts': conflicts}
