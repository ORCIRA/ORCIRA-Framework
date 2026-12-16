"""Consolidate reviewed duplicate entry questions without rewriting historical references."""
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

import semantic as audit

PREFIX = "urn:orcira:core:"


def _routes(graph):
    incoming, outgoing, ids = set(), defaultdict(dict), set()
    for edge in graph["transitions"]:
        key = edge["id"]
        if key in ids:
            raise ValueError(f"Duplicate transition {key}")
        ids.add(key)
        incoming.add(edge["targetQuestionId"])
        outgoing[edge["sourceQuestionId"]][key] = edge
    return incoming, outgoing


def consolidate(g):
    """Return a fresh graph. Aliases are review metadata, never policy redirects."""
    if not __debug__:
        raise RuntimeError("The semantic audit requires assertions enabled")
    if any(k in g["metadata"] for k in ("questionAliases", "transitionAliases")):
        raise ValueError("Consolidation must precede alias publication")
    pins = audit.d["metadata"]["sources"]
    if any(g["metadata"]["sources"].get(k) != v or sha256(Path(v["path"]).read_bytes()).hexdigest() != v["sha256"]
           for k, v in pins.items()):
        raise ValueError("Working definition sources changed")
    profiles = audit.working / "event-profiles/definitions.json"
    if (len(audit.candidates) != 40 or sha256(profiles.read_bytes()).hexdigest()
            != "a21f88a7f52145bbc642685cb232321b621df6359cdd08e3693098038a7c8196"):
        raise ValueError("Re-review equivalence groups and interpretation profiles")

    questions = {q["id"]: q for q in g["questions"]}
    entries = set(g["entryQuestionIds"])
    if len(questions) != len(g["questions"]) or len(entries) != len(g["entryQuestionIds"]):
        raise ValueError("Duplicate question or entry ID")
    incoming, outgoing = _routes(g)
    _, original = _routes(audit.d)

    def unchanged(k):
        # Every approved member originally had zero incoming edges. One new lead
        # (e.g. Q1 -> Q43) makes the entire group ineligible.
        uri = PREFIX + k
        if uri not in entries or uri in incoming or outgoing[uri] != original[uri]:
            return False
        expected = deepcopy(audit.qs[k])
        if audit.cn[k].get("resumePrerequisites"):
            expected["metadata"]["resumePrerequisites"] = audit.cn[k]["resumePrerequisites"]
        return questions.get(uri) == expected

    aliases, transitions = {}, {}
    for group in audit.candidates:
        if not all(map(unchanged, group)):
            continue
        canonical, *others = sorted(group, key=lambda k: int(k[1:]))
        for old in others:
            aliases[old] = canonical
            for edge in outgoing[PREFIX + old].values():
                target = edge["targetQuestionId"].removeprefix(PREFIX)
                suffix = f"-{edge['guardOutcome']}-{target}"
                if PREFIX + canonical + suffix not in outgoing[PREFIX + canonical]:
                    raise ValueError(f"Missing canonical route for {edge['id']}")
                transitions[old + suffix] = canonical + suffix

    result = deepcopy(g)
    removed = {PREFIX + k for k in aliases}
    result["questions"] = [q for q in result["questions"] if q["id"] not in removed]
    result["entryQuestionIds"] = [k for k in result["entryQuestionIds"] if k not in removed]
    result["transitions"] = [e for e in result["transitions"] if e["sourceQuestionId"] not in removed]
    result["metadata"].update(questionAliases=aliases, transitionAliases=transitions)
    return result
