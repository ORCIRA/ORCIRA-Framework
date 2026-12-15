#!/usr/bin/env python3
"""Review Core duplicate candidates without rewriting any IDs or histories.

From the repository root run python3 -B examples/investigations/v5/aliases.py GRAPHFILE
The argument is the draft.4 definition or its draft.5 successor. JSON goes to stdout.
"""
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import sys


PREFIX = "urn:orcira:core:"
TOKEN = re.compile(r"\bQ\d+\b")
FIELDS = ("proposition", "parameters", "applicabilityCriteria", "assessmentCriteria", "evidenceRequirements")
PAIRS = (("Q235", "Q291"), ("Q315", "Q371"), ("Q505", "Q515"))
FOCUS = {q for pair in PAIRS for q in pair}
EXAMPLES = Path("examples/investigations")
BASE = EXAMPLES / "blind/shared/core.definition.json"
CORE = Path("drafts/core")
PINS = {
    BASE: "f7786cf3c612024599a1716d52095460f942eb30cdceeaa8a794f977efaf9314",
    CORE / "tensor.core.graph.json": "72a4e8a80ae9b20538b80a282f96882b65595ff6887b7161cfc64fca3ba5dc55",
    CORE / "entry-evidence-criteria.json": "98df19d3f63ac91979376ffb9421058f2cb0ded7b43312f86057efe8febb7b3d",
    CORE / "event-profiles/definitions.json": "a21f88a7f52145bbc642685cb232321b621df6359cdd08e3693098038a7c8196",
    CORE / "event-profiles/catalog.json": "1166c8423df3f6759847d788e8aebb0e888622532da2ebcff09fb267cd5f75b1",
}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def encode(item):
    return json.dumps(item, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def local(urn):
    check(urn.startswith(PREFIX), urn)
    return urn[len(PREFIX):]


def documents(raw):
    pinned = []
    for path, digest in PINS.items():
        data = path.read_bytes()
        check(sha256(data).hexdigest() == digest, f"Changed input {path}")
        pinned.append(json.loads(data))
    base, source, criteria, profiles, catalog = pinned
    draft = json.loads(raw)
    if draft["version"] == "4.0.0-draft.4":
        check(sha256(raw).hexdigest() == PINS[BASE], "Unexpected draft.4 artifact")
    else:
        check(draft["version"] == "4.0.0-draft.5", "Unreviewed version")
        check(draft["metadata"]["derivedFrom"] == dict(version=base["version"], sha256=PINS[BASE]),
              "Wrong draft.5 parent")
        # Apply just the permitted changes to a private, in-memory comparison copy.
        base["entryQuestionIds"].append(PREFIX + "handoff")
        for question in base["questions"]:
            meta = question["metadata"]
            if "own-bound-assessment-evidence" in meta.get("resumePrerequisites", []):
                meta["resumePrerequisites"].remove("own-bound-assessment-evidence")
                meta["assessmentEvidence"] = "visit-bound"
            if question["id"] == PREFIX + "handoff":
                meta["resumePrerequisites"] = ["case-inventory"]
    for key in ("id", "questions", "entryQuestionIds", "transitions"):
        check(encode(draft[key]) == encode(base[key]), f"Unexpected change to {key} or registry order")
    for key in ("sources", "questionAliases", "transitionAliases"):
        check(draft["metadata"][key] == base["metadata"][key], f"Changed {key}")
    for ref in draft["metadata"]["sources"].values():
        check(ref["sha256"] == PINS[Path(ref["path"])], ref["path"])
    return dict(draft=draft, source=source, criteria=criteria, profiles=profiles, catalog=catalog)


def partition(keys, signature):
    groups = defaultdict(list)
    for key in keys:
        groups[signature(key)].append(key)
    return list(groups.values())


def summary(groups):
    return dict(classes=len(groups), repeated=sum(len(g) > 1 for g in groups),
                members=sum(len(g) for g in groups if len(g) > 1),
                pairs=sum(len(g) * (len(g) - 1) // 2 for g in groups))


def refine(docs):
    """Compute an upper bound. Distinct colors cannot be exchanged by a valid rename."""
    graph, source = docs["draft"], docs["source"]
    questions = {local(q["id"]): q for q in graph["questions"]}
    nodes = {n["id"]: n for n in source["nodes"]}
    edges = {e["id"]: e for e in source["edges"]}
    entries = set(map(local, graph["entryQuestionIds"]))
    cards = docs["criteria"]["nodes"]
    profiles = {q: {p: rows[q] for p, rows in docs["profiles"]["profiles"].items() if q in rows}
                for q in questions}
    fields = {k: encode([q[f] for f in FIELDS]) for k, q in questions.items()}
    check(all(not TOKEN.search(v) for v in fields.values()), "Review embedded IDs in meaning fields")
    meanings = partition(questions, fields.get)
    check(all(k in nodes for g in meanings if len(g) > 1 for k in g), "Review a nonnumeric candidate")

    # Mask references to *all* other IDs here so a simultaneous swap remains possible.
    def mask(item, refs):
        return TOKEN.sub(lambda m: refs.get(m[0], "@other"), encode(item))

    def label(k):
        return mask([questions[k], k in entries, cards.get(k), profiles[k],
                     nodes.get(k), k in source["entryNodeIds"]], {k: "@self"})

    incoming, outgoing = defaultdict(list), defaultdict(list)
    for edge in graph["transitions"]:
        a, b = (local(edge[k + "QuestionId"]) for k in ("source", "target"))
        original = edges.get(edge.get("metadata", {}).get("sourceEdgeId"))
        payload = mask([edge, original], {a: "@from", b: "@to"})
        outgoing[a].append((b, payload, edge["id"]))
        incoming[b].append((a, payload, edge["id"]))

    groups = partition(questions, label)
    rounds = [summary(groups)]
    while True:
        colors = {k: i for i, group in enumerate(groups) for k in group}

        def neighbors(rows):
            return tuple(sorted((payload, colors[k]) for k, payload, _ in rows))

        refined = partition(questions, lambda k: (colors[k], neighbors(incoming[k]), neighbors(outgoing[k])))
        rounds.append(summary(refined))
        if refined == groups:
            break
        groups = refined
    candidates = tuple(tuple(g) for g in groups if len(g) > 1)
    check(candidates == PAIRS, f"Re-review residual classes {candidates}")
    members = {}
    for k in sorted(FOCUS):
        meta = questions[k]["metadata"]
        members[k] = dict(title=meta["title"], source=meta["source"]["references"][0],
                          profiles={p: row["id"] for p, row in profiles[k].items()},
                          entry=k in entries, prerequisites=meta.get("resumePrerequisites", []),
                          assessmentEvidence=meta.get("assessmentEvidence"),
                          sameFiveFields=[p for p in questions if p != k and fields[p] == fields[k]],
                          incoming=[local(e) for _, _, e in incoming[k]],
                          outgoing=[local(e) for _, _, e in outgoing[k]])
    return dict(questions=len(questions), unorderedPairs=len(questions) * (len(questions) - 1) // 2,
                fields=FIELDS, meanings=summary(meanings), fullLabelRounds=rounds,
                residualClasses=candidates, members=members)


def comparable(docs):
    """Ignore registry order only. Retain multiplicity and separately check route order."""
    parts, order = {}, {}
    for name, registries, routes, field in (
        ("draft", ("questions", "entryQuestionIds", "transitions"), "transitions", "sourceQuestionId"),
        ("source", ("nodes", "entryNodeIds", "edges"), "edges", "source"),
    ):
        graph = docs[name]
        parts[name] = {k: v for k, v in graph.items() if k not in registries}
        for key in registries:
            parts[name + "." + key] = sorted(map(encode, graph[key]))
        order[name] = defaultdict(list)
        for edge in graph[routes]:
            order[name][edge[field]].append(edge)
    restoration = dict(docs["criteria"]["restoration"])
    for key in ("baseNodeIds", "restoredNodeIds", "resumeEntryIds"):
        restoration[key] = sorted(restoration[key])
    parts.update(criteria=dict(docs["criteria"], restoration=restoration),
                 profiles=docs["profiles"], catalog=docs["catalog"])
    return parts, order


def permutations(docs, candidates):
    """Exhaust the 2^3 remaining renamings in every value, key, URN and edge ID."""
    encoded = encode(docs)
    canonical, order = comparable(docs)
    trials = []
    for active in product((False, True), repeat=len(candidates)):
        pairs = [pair for pair, flag in zip(candidates, active) if flag]
        mapping = {a: b for pair in pairs for a, b in (pair, pair[::-1])}
        swapped = json.loads(TOKEN.sub(lambda m: mapping.get(m[0], m[0]), encoded))
        parts, swapped_order = comparable(swapped)
        changes = [key for key in canonical if parts[key] != canonical[key]]
        exact = not changes and order == swapped_order
        check(exact == (active[0] == active[1]), f"Re-review swap {pairs}")
        trials.append(dict(swaps=pairs, exact=exact, differingCollections=changes,
                           orderedDocumentsEqual=swapped == docs, outgoingOrderEqual=order == swapped_order))
    return trials


def history(docs):
    """Separate release provenance, test fixtures, authored paths and saved visits."""
    manifest = {}

    def read(path):
        data = path.read_bytes()
        manifest[str(path)] = sha256(data).hexdigest()
        return json.loads(data)

    inventory = read(CORE / "coverage-inventory.json")
    review = read(CORE / "reviews/2026-10-12-restoration/analysis.json")
    scenarios = read(CORE / "scenarios/entry-evidence-cases.json")
    path = inventory["published"]["path"]
    release = read(Path(path))
    check(manifest[path] == review["source"]["sha256"] == inventory["published"]["sha256"], path)
    source_nodes = {n["id"]: n for n in docs["source"]["nodes"]}
    lineage = {}
    for pair in PAIRS:
        for k in pair:
            row = next(i for i in inventory["originalQuestions"] if i["sourceId"] == k)
            former = next(i for i in review["questions"] if i["sourceId"] == k)
            node = next(i for i in release["nodes"] if i["id"] == k)
            ref = source_nodes[k]["extensions"]["tensor:sourceQuestion"]
            check(ref == dict(version=release["version"], sha256=manifest[path], nodeId=k), k)
            check(row["activeId"] == k and row["currentPredicate"] == source_nodes[k]["text"], k)
            check(row["sourceDuplicateIds"] == former["sourceDuplicateIds"] == list(pair), k)
            check(row["sourceText"] == former["sourceText"] == node["text"], k)
            fixtures = [s for s in scenarios["restoredCases"] if s["nodeId"] == k]
            check([s["id"] for s in fixtures] == row["scenarioRefs"] and
                  {s["expectedAnswer"] for s in fixtures} == {"yes", "no", "unknown"}, k)
            lineage[k] = dict(label=node["label"], firstRemovedAt=row["firstRemovedAt"],
                              restored=former["disposition"], scenarios=row["scenarioRefs"],
                              incoming=[e["id"] for e in release["edges"] if e["target"] == k],
                              outgoing={e["decision"]: e["target"] for e in release["edges"] if e["source"] == k})
        a, b = pair
        check(lineage[a]["outgoing"] != lineage[b]["outgoing"], f"Review release routes for {pair}")

    directory = Path("review/core-investigations")
    baseline = [c for f in ("cloud", "endpoint", "identity", "mail", "services")
                for c in read(directory / (f + ".json"))]
    uses = [dict(case=c["id"], step=i, question=s["q"], answer=s["answer"], parent=s["from"])
            for c in baseline for i, s in enumerate(c["steps"], 1) if s["q"] in FOCUS]
    check(uses == [dict(case="13", step=8, question="Q505", answer="yes", parent=0)], "Baseline changed")
    records = [read(EXAMPLES / f"v4/shared/{i:02}.record.json") for i in range(1, 21)]
    visits = [local(e["questionId"]) for r in records for e in r["entries"] if e["type"] == "QuestionInstance"]
    limitations = [r["metadata"]["caseId"] for r in records for e in r["entries"]
                   if "Q505" in TOKEN.findall(encode(e.get("limitations", [])))]
    selections = [s for e in records[12]["entries"] for s in e.get("selections", [])]
    check(not FOCUS.intersection(visits) and limitations == ["13"], "Review v4 saved visits")
    check(any(s["transitionId"] == PREFIX + "Q426-no-Q493" for s in selections), "Review saved case 13")
    reader_groups = {}
    for group, names in (("original", "red blue green yellow"), ("repeat", "east west"),
                         ("unseen", "alpha beta"), ("retest", "iris jade"),
                         ("confirmation", "maple pine"), ("transfer", "north south")):
        raw = [c for n in names.split() for c in read(EXAMPLES / f"blind/trial/{n}.json")]
        steps = [s["q"] for c in raw for s in c["steps"]]
        check(not FOCUS.intersection(steps), f"Review raw {group} reader paths")
        reader_groups[group] = dict(submissions=len(raw), steps=len(steps), candidateSteps=0)
    references = {}
    for file in (directory / "exchange.mjs", CORE / "reviews/2026-02-12-final-core-pass-review.md",
                 Path("tests/legacy/test_semantic_routing.py")):
        references[str(file)] = [{"line": i, "text": line.strip()}
                                 for i, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1)
                                 if FOCUS.intersection(TOKEN.findall(line))]
    digest = sha256(encode(manifest).encode()).hexdigest()
    check(digest == "90966f01c5a344d23eaf1a4b6b0fcd8e0ed9238bcbe25f871eb6488a0885f19a",
          "Re-review the historical JSON corpus")
    return dict(release=release["version"], releaseAndRestoration=lineage, references=references,
                authoredBaseline=dict(cases=len(baseline), candidateSteps=uses),
                v4Saved=dict(cases=len(records), visits=len(visits), candidateVisits=0,
                             q505LimitationOnly=limitations, case13Selection="Q426-no-Q493"),
                frozenReaderPaths=reader_groups, historicalFiles=len(manifest),
                historicalPathDigestMapSha256=digest)


def audit(path):
    raw = Path(path).read_bytes()
    docs = documents(raw)
    graph = docs["draft"]
    comparison = refine(docs)
    trials = permutations(docs, comparison["residualClasses"])
    aliases = {key: graph["metadata"][key] for key in ("questionAliases", "transitionAliases")}
    check(not FOCUS.intersection(TOKEN.findall(encode(aliases))), "Existing alias references a candidate")
    reasons = (
        "Only the joint Cloud swap preserves the distinct Q235 yes to Q315 and Q291 yes to Q371 routes.",
        "Q315 and Q371 have different incoming selections. The Cloud profile tests explicitly reference Q315.",
        "An independent swap preserves the current graph. Baseline case 13 and its binding explicitly name Q505.",
    )
    decisions = [dict(pair=pair, decision="keep", reason=reason) for pair, reason in zip(PAIRS, reasons)]
    return dict(version=graph["version"], sha256=sha256(raw).hexdigest(),
                pins={str(p): v for p, v in PINS.items()}, transitions=len(graph["transitions"]),
                comparison=comparison, trials=trials, symmetriesIncludingIdentity=sum(t["exact"] for t in trials),
                existingAliases={k: len(v) for k, v in aliases.items()}, newAliases=0,
                history=history(docs), decisions=decisions,
                rationale="Each ID has its own release routes, source attribution, profile ID and outcome fixtures. "
                          "Renaming all references together preserves more information than merging identities. "
                          "Keep visit, evidence and selected transition identities independent.",
                scope="Exact compares the draft, source, criteria, profiles and catalog as labeled collections. "
                      "Only registry order and three restoration membership lists are ignored. "
                      "Outgoing order is checked separately. Historical samples do not establish equal findings "
                      "or cover private Business and Vendor mappings.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -B aliases.py GRAPHFILE")
    print(json.dumps(audit(sys.argv[1]), indent=2, ensure_ascii=False))
