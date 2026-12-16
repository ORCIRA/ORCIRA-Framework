"""Offline, deliberately partial CASE/UCO 1.5.0 projection of seven synthetic bundles."""
import argparse
import hashlib
import json
import re
import statistics
import subprocess
import sys
import uuid
from collections import Counter
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from rdflib import Graph, Literal, Namespace, RDF, URIRef, XSD

ROOT = Path(__file__).resolve().parents[3]
UCO = "https://ontology.unifiedcyberontology.org/uco/"
C, A, AN, ID, TOOL = [Namespace(UCO + part + "/") for part in
                      ("core", "action", "analysis", "identity", "tool")]
I = Namespace("https://ontology.caseontology.org/case/investigation/")
PREFIX = "tensor-study/1/"
R = URIRef


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fixture(path):
    bundle = read(path)
    record = bundle["record"]
    artifact, = bundle["definitions"]
    ref, = record["definitionReferences"]
    definition = json.loads(artifact["content"])
    check(sha(artifact["content"].encode()) == ref["sha256"], "definition bytes")
    check((definition["id"], definition["version"]) == (ref["id"], ref["version"]), "version")
    return record, definition


def profile_facts(record):
    """Triples in the study's small vocabulary. Pairs stay paired. Never infer from prose."""
    for e in record["entries"]:
        key = e["id"]
        yield key, "entryType", e["type"]
        yield key, "attributedTo", R(e["attribution"]["actorId"])
        for field in ("kind", "identityStatus", "availability", "outcome", "disposition", "stage"):
            if field in e:
                yield key, field, e[field]
        if "definitionRef" in e:
            ref = e["definitionRef"]
            yield key, "question", R(e["questionId"])
            yield key, "definition", R(ref["id"])
            yield key, "definitionVersion", ref["version"]
            yield key, "definitionDigest", ref["sha256"]
        for field in ("targetInstanceId", "selectedAssessmentId", "targetInvestigationId", "decisionId"):
            if field in e:
                yield key, field, R(e[field])
        for field in ("selectedInputIds", "reviewedEntryIds", "triggeringEntryIds", "evidenceRefIds"):
            for obj in e.get(field, []):
                yield key, field, R(obj)
        for item in e.get("inputs", []):
            yield key, "input/" + item["role"], R(item["entryId"])
        for item in e.get("selections", []):
            yield key, "route/" + item["transitionId"], R(item["targetInstanceId"])
        if "supersedes" in e:
            yield key, "supersedes", R(e["supersedes"]["entryId"])
            yield key, "revisionReason", e["supersedes"]["reason"]
        if "applicability" in e:
            yield key, "applicability", e["applicability"]["status"]
        for reason in e.get("unknownReasons", []):
            yield key, "unknownCode", reason["code"]
        if e["type"] == "PolicyReference":
            yield key, "policyIdentity", e["policyIdentity"]
            yield key, "policyVersion", e["version"]
        for status, refs in (("policyStatus", "policyRefIds"), ("authorityStatus", "authorityRefIds")):
            if status in e:
                yield key, status, e[status]["status"]
                for obj in e[status].get(refs, []):
                    yield key, refs, R(obj)
        if "policyBinding" in e:
            yield key, "policyBinding", R(e["policyBinding"]["policyRefId"])


def project(g, record, definition):
    """Use only released classes and properties. Local relationship strings need agreement."""
    inv = R(record["investigationId"])
    g.add((inv, RDF.type, I.Investigation))
    g.add((inv, C.description, Literal(record["scope"]["purpose"])))
    for q in definition["questions"]:
        g.add((R(q["id"]), RDF.type, C.UcoObject))
        g.add((R(q["id"]), C.name, Literal(q["prompt"])))
    g.add((R(definition["id"]), RDF.type, C.UcoObject))
    for e in record["entries"]:
        k, t = R(e["id"]), e["type"]
        cls = C.UcoObject
        if t == "Actor":
            cls = ID.Identity if e["kind"] == "human" else TOOL.Tool
            g.add((k, C.name, Literal(e["label"])))
        if t == "Observation":
            cls = C.Annotation
            for eid in e["evidenceRefIds"]:
                g.add((k, C.object, R(eid)))
            g.add((k, C.statement, Literal(e["statement"])))
        if t == "Assessment":
            cls = AN.AnalyticResult
            action = R(k + ":study-analysis")
            g.add((action, RDF.type, I.InvestigativeAction))
            g.add((action, RDF.type, AN.Analysis))
            g.add((action, A.performer, R(e["attribution"]["actorId"])))
            for item in e["inputs"]:
                g.add((action, A.object, R(item["entryId"])))
            g.add((action, A.result, k))
            g.add((k, AN.originatingAnalysis, action))
            g.add((inv, C.object, action))
        g.add((inv, C.object, k))
        g.add((k, RDF.type, cls))
        g.add((k, C.objectCreatedTime, Literal(e["recordedAt"], datatype=XSD.dateTime)))
        for field in ("rationale", "description", "operationDescription"):
            if field in e:
                g.add((k, C.description, Literal(e[field])))
        if t == "Hypothesis":
            g.add((k, C.description, Literal(e["statement"])))
    for src, role, value in profile_facts(record):
        if isinstance(value, URIRef):
            rel = R("urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, json.dumps([src, role, value]))))
            g.add((rel, RDF.type, C.Relationship))
            g.add((rel, C.source, R(src)))
            g.add((rel, C.target, value))
            g.add((rel, C.isDirectional, Literal(True)))
            g.add((rel, C.kindOfRelationship, Literal(PREFIX + role)))
            g.add((inv, C.object, rel))
        else:
            g.add((R(src), C.tag, Literal(PREFIX + role + "/" + value)))


def recover(g):
    facts = set()
    for rel in g.subjects(RDF.type, C.Relationship):
        role = str(g.value(rel, C.kindOfRelationship))
        if role.startswith(PREFIX) and g.value(rel, C.isDirectional) == Literal(True):
            facts.add((str(g.value(rel, C.source)), role[len(PREFIX):], g.value(rel, C.target)))
    for key, tag in g.subject_objects(C.tag):
        if str(tag).startswith(PREFIX):
            role, val = str(tag)[len(PREFIX):].split("/", 1)
            facts.add((str(key), role, val))
    return facts


def validate(path, valid=True):
    result = subprocess.run([str(Path(sys.executable).with_name("case_validate")),
                             "--built-version", "case-1.5.0", "--allow-info", str(path)],
                            capture_output=True, text=True)
    report = result.stdout + result.stderr
    check(result.returncode == (0 if valid else 1) and f"Conforms: {valid}" in report, report[:1800])
    info = report.count("Severity: sh:Info")
    check(info == report.count("Message: UcoThings are suggested to end with a UUID."), "other info")
    if not valid:
        check("target" in report and "MinCount" in report, report[:900])
    return info


def exercise(g, expected, folder):
    original = folder / "profile.ttl"
    g.serialize(destination=original, format="turtle")
    info = validate(original)
    loaded = Graph().parse(original, format="turtle")
    check(set(loaded) == set(g), "RDF triple drift")
    check(recover(loaded) == expected, "controlled fact drift")
    # Give each change a stable identity. Check a bundle of losses as one graph.
    for role in ("unknownCode", "definitionDigest", "policyVersion", "stage"):
        key, tag = min((s, t) for s, t in loaded.subject_objects(C.tag)
                       if str(t).startswith(PREFIX + role + "/"))
        loaded.remove((key, C.tag, tag))
    for role in ("supersedes", "input/supports", "selectedAssessmentId"):
        rel = min(loaded.subjects(C.kindOfRelationship, Literal(PREFIX + role)))
        loaded.remove((rel, C.kindOfRelationship, None))
    # The same two destinations and routes, attached to one another incorrectly.
    routes = sorted(rel for rel, name in loaded.subject_objects(C.kindOfRelationship)
                    if str(name).startswith(PREFIX + "route/") and
                    ":cloud-review:" in str(loaded.value(rel, C.source)))
    a, b = routes
    left, right = loaded.value(a, C.target), loaded.value(b, C.target)
    check(left != right, "need distinct targets")
    loaded.set((a, C.target, right))
    loaded.set((b, C.target, left))
    mutated = folder / "changed.ttl"
    loaded.serialize(destination=mutated, format="turtle")
    validate(mutated)
    received = recover(Graph().parse(mutated, format="turtle"))
    lost, extra = expected - received, received - expected
    check(len(lost) == 9 and len(extra) == 2, "unexpected control result")
    loaded.remove((a, C.target, None))
    broken = folder / "missing-target.ttl"
    loaded.serialize(destination=broken, format="turtle")
    validate(broken, valid=False)
    return {"source_identifier_advisories": info, "profile": "CASE shapes pass, selected facts match",
            "changed": "CASE shapes pass, selected facts differ",
            "lost_by_role": Counter(role.split("/")[0] for _, role, _ in lost),
            "unexpected_route_pairs": len(extra),
            "missing_target": "CASE shapes reject a relationship missing its required target"}


def main(folder):
    g = Graph()
    expected, rows, counts = set(), {}, Counter()
    paths = sorted((ROOT / "core/v0.1.0-draft.1/examples").glob("*.bundle.json"))
    paths += sorted((ROOT / "examples/investigations/v1").glob("*.bundle.json"))
    check(len(paths) == 7, "expected the seven study fixtures")
    for path in paths:
        rec, d = fixture(path)
        project(g, rec, d)
        facts = set(profile_facts(rec))
        check(not expected.intersection(facts), "unexpected duplicate facts across fixtures")
        expected.update(facts)
        entries = rec["entries"]
        outcomes = Counter(e["outcome"] for e in entries if e["type"] == "Assessment")
        counts.update(e["type"] for e in entries)
        rows[path.name.split(".")[0]] = {
            "sha256": sha(path.read_bytes()), "entries": len(entries),
            "questions": len(d["questions"]), "outcomes": outcomes,
            "supersessions": sum("supersedes" in e for e in entries),
            "branching_decisions": sum(len(e.get("selections", [])) > 1 for e in entries),
            "selected_facts": len(facts)}
    results = exercise(g, expected, folder)
    graph = read(ROOT / "drafts/core/tensor.core.graph.json")
    prompts = [n["text"] for n in graph["nodes"]]
    wc = [len(s.split()) for s in prompts]
    criteria = read(ROOT / "drafts/core/entry-evidence-criteria.json")["nodes"]
    # A review queue, never an assertion of semantic equivalence.
    groups = {}
    for node in graph["nodes"]:
        q = node["id"]
        rules = {key: val for key, val in criteria[q].items() if key != "nodeId"}
        leads = sorted((e["decision"], e["target"]) for e in graph["edges"] if e["source"] == q)
        key = (node["text"], node["label"], node["category"], node["archetype"],
               json.dumps(rules, sort_keys=True), tuple(leads))
        groups.setdefault(key, []).append(q)
    repeated = [ids for ids in groups.values() if len(ids) > 1]
    return {"study": "Scoped CASE projection, seven fictional cases only",
            "versions": {pkg: version(pkg) for pkg in ("case-utils", "pyshacl", "rdflib")},
            "graph": {"version": graph["version"], "questions": len(prompts),
                      "repeated_prompts": sum(v > 1 for v in Counter(prompts).values()),
                      "ids_sharing_prompt": sum(v for v in Counter(prompts).values() if v > 1),
                      "review_group_count": len(repeated),
                      "review_group_ids": sum(map(len, repeated)), "review_groups": repeated,
                      "distinct_prompts": len(set(prompts)), "median_words": statistics.median(wc),
                      "max_words": max(wc), "at_least_25_words": sum(n >= 25 for n in wc),
                      "includes_bound": sum(bool(re.search(r"\bbound\b", s, re.I)) for s in prompts),
                      "routes": len(graph["edges"])},
            "fixtures": rows, "totals": counts, "selected_facts": len(expected),
            "triples": len(g), "controls": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graphs", type=Path, help="New folder for the three trial Turtle files")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        if args.graphs:
            args.graphs.mkdir()
        print(json.dumps(main(args.graphs or Path(tmp)), indent=2, sort_keys=True))
