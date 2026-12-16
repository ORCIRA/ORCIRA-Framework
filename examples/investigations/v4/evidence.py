"""Reconcile observations of one proposition with fixed subjects and time bounds."""

_FIELDS = {"id", "claim", "origin", "reference", "outcome", "covered"}


def _text(value):
    return isinstance(value, str) and bool(value) and value == value.strip()


def reconcile_claim(claim, observations):
    """Return a finding plus a lossless audit history in input order.

    Callers supply a scoped claim key, original source identity and stable,
    source-qualified evidence reference. covered=True attests to authoritative
    search coverage of the entire claim. This function cannot verify that claim.
    """
    if not _text(claim) or not isinstance(observations, list):
        raise ValueError("Expected a scoped claim and a list of observations")

    history, active = {}, {}
    # Copies can share an origin or a reference. Keep even historical links
    # between sources so that revising a report cannot create independence.
    parent = {}

    def root(key):
        parent.setdefault(key, key)
        while key != parent[key]:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    for i, obs in enumerate(observations):
        if (not isinstance(obs, dict) or not _FIELDS <= obs.keys()
                or obs.keys() - _FIELDS - {"supersedes"}
                or any(not _text(obs[k]) for k in obs if k != "covered")
                or type(obs["covered"]) is not bool
                or obs["outcome"] not in ("yes", "no", "unknown")):
            raise ValueError(f"Malformed observation at index {i}")
        key = obs["id"]
        if obs["claim"] != claim or key in history:
            raise ValueError(f"Wrong claim or duplicate ID at index {i}")
        if "supersedes" in obs:
            prior = obs["supersedes"]
            if prior not in active or active[prior]["origin"] != obs["origin"]:
                raise ValueError("Revision requires an earlier active ID from the same origin")
            del active[prior]
        parent[root(("reference", obs["reference"]))] = root(("origin", obs["origin"]))
        history[key] = active[key] = obs.copy()

    groups = {}
    positives, negatives, uncovered = [], [], []
    for key, obs in active.items():
        groups.setdefault(root(("origin", obs["origin"])), []).append(key)
        if obs["outcome"] == "yes":
            positives.append(key)
        elif obs["outcome"] == "no":
            (negatives if obs["covered"] else uncovered).append(key)

    if positives and negatives:
        outcome, reason = "unknown", "conflict"
    elif positives:
        outcome, reason = "yes", "positive_evidence"
    elif negatives:
        outcome, reason = "no", "covered_negative"
    elif uncovered:
        outcome, reason = "unknown", "insufficient_coverage"
    else:
        outcome, reason = "unknown", "unresolved" if active else "no_evidence"

    return {
        "outcome": outcome, "reason": reason,
        "independentOrigins": len(groups), "originGroups": list(groups.values()),
        "activeIds": list(active), "supersededIds": [k for k in history if k not in active],
        "positiveIds": positives, "coveredNegativeIds": negatives,
        "uncoveredNegativeIds": uncovered, "history": list(history.values()),
    }
