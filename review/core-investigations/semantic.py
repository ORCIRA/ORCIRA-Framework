"""Run from the framework root with Python 3. Pass --rows for all questions, --groups for all repeated meanings."""
import collections
import csv
import hashlib
import json
from pathlib import Path
import sys

root = Path("examples/investigations/v3")
working = Path("drafts/core")
raw = (root / "core.definition.json").read_bytes()
assert hashlib.sha256(raw).hexdigest() == "ab61b5283978fa4bc3bd4620b0748cdbbac2169215aa5e55239bda88278393bb"
d = json.loads(raw)
g = json.loads((working / "tensor.core.graph.json").read_bytes())
c = json.loads((working / "entry-evidence-criteria.json").read_bytes())
p = json.loads((working / "event-profiles/definitions.json").read_bytes())
catalog = json.loads((working / "event-profiles/catalog.json").read_bytes())
assert set(p["profiles"]) == set(catalog["profiles"])
assert p["graphSha256"] == c["graphSha256"] == hashlib.sha256((working / "tensor.core.graph.json").read_bytes()).hexdigest()
assert catalog["criteriaSha256"] == hashlib.sha256((working / "entry-evidence-criteria.json").read_bytes()).hexdigest()
qs = {q["metadata"]["displayId"]: q for q in d["questions"]}
assert len(qs) == len(d["questions"]) == 620
assert all(q["id"] == "urn:orcira:core:" + k for k, q in qs.items())

def encode(a):
    return json.dumps(a, sort_keys=True, ensure_ascii=False)

def group(v):
    groups = collections.defaultdict(list)
    for k, q in qs.items():
        groups[encode(v(k, q))].append(k)
    return list(groups.values())

def diff(ids, f):
    return len({encode(f(z)) for z in ids}) > 1

def omit(item, *fields):
    return {j:v for j,v in item.items() if j not in fields}

cn = c["nodes"]
nodes = {n["id"]: n for n in g["nodes"]}
assert set(cn) == set(nodes)
for k, q in qs.items():
    assert set(q["assessmentCriteria"]) == {"yes", "no", "unknown"}
    if k in cn:
        assert cn[k]["predicate"] == q["prompt"] == nodes[k]["text"]
        assert cn[k]["boundSubjectFields"] == [f for f in q["parameters"] if f not in ("window", "subject")]
        assert q["assessmentCriteria"] == c["rules"][cn[k]["rule"]]
        assert q["metadata"]["domain"] == cn[k]["domain"]
    for name, param in q["parameters"].items():
        assert param["required"] is True
        assert param["bindsTo"] == ("timeContext" if name == "window" else "subject:" + name)

fields = ("parameters", "proposition", "applicabilityCriteria", "assessmentCriteria", "evidenceRequirements")
groups = group(lambda k,q: [q[j] for j in fields])
dups = [v for v in groups if len(v) > 1]
canon = {i:v[0] for v in groups for i in v}
entries = {z.split(":")[-1] for z in d["entryQuestionIds"]}
assert entries == set(g["entryNodeIds"])
pred = {k:set() for k in qs}
succ = {k:set() for k in qs}
for e in d["transitions"]:
    s,t = e["sourceQuestionId"].split(":")[-1], e["targetQuestionId"].split(":")[-1]
    pred[t].add((e["guardOutcome"],s))
    succ[s].add((e["guardOutcome"],t))
ext = collections.defaultdict(list)
for e in g["edges"]:
    ext[e["source"]].append(encode(e["extensions"]))

def discovery(k):
    return [omit(i, "id", "source") for i in nodes[k]["extensions"].get("tensor:discoveryOptions", [])]

def profiles(k):
    return {z:omit(pf[k], "id", "graphNodeId") for z,pf in p["profiles"].items() if k in pf}

comparisons = {
    "entry": lambda z:z in entries,
    "routes": lambda z:sorted(succ[z]),
    "inbound": lambda z:sorted(pred[z]),
    "projected routes": lambda z:sorted((a,canon[t]) for a,t in succ[z]),
    "projected inbound": lambda z:sorted((a,canon[t]) for a,t in pred[z]),
    "facet": lambda z:cn[z].get("sourceFacet"),
    "title": lambda z:qs[z]["metadata"]["title"],
    "profiles": profiles,
    "source criteria": lambda z:omit(cn[z], "nodeId"),
    "discovery options": discovery,
    "outbound routing context": lambda z:sorted(ext[z]),
}
differences = {v[0]: [n for n,f in comparisons.items() if diff(v,f)] for v in dups}
candidates = [v for v in dups if not differences[v[0]]]

def projection(pools):
    mp = {x:v[0] for v in pools for x in v}
    edges = {(mp.get(s,s), a, mp.get(t,t)) for s,e in succ.items() for a,t in e}
    return {
        "ids": len(qs)-sum(len(v)-1 for v in pools),
        "entryIds": len({mp.get(x,x) for x in entries}),
        "triples": len(edges),
        "loops": sum(s == t for s,_,t in edges),
    }

def rows():
    yield ("id","domain","title","rule","prompt","bound parameters","entry or reached","resume requirements","same meaning as","group differences","interpretation profiles","yes","no","unknown")
    for k,q in qs.items():
        n = cn.get(k,{})
        yield (k,q["metadata"]["domain"],q["metadata"]["title"],n.get("rule",k),q["prompt"],
               ", ".join(q["parameters"]),"entry" if k in entries else "reached",
               ", ".join(n.get("resumePrerequisites",[])),canon[k],
               ", ".join(differences.get(canon[k],[])),", ".join(profiles(k)),
               *(q["assessmentCriteria"][z] for z in ("yes","no","unknown")))

def stats():
    title_groups = group(lambda k,q:q["metadata"]["title"])
    conflict = [v for v in title_groups if diff(v,lambda z:canon[z])]
    profile_diffs = collections.Counter((pe["boundSubjectFields"] != cn[k]["boundSubjectFields"],pe["predicate"] != cn[k]["predicate"])
        for z in p["profiles"].values() for k,pe in z.items())
    return {
        "summary": {
            "prompts": len(group(lambda k,q:q["prompt"])),
            "titles": len(title_groups),
            "applicability": len(group(lambda k,q:q["applicabilityCriteria"])),
            "requirements": len(group(lambda k,q:q["evidenceRequirements"])),
            "titles spanning meanings": len(conflict),
            "questions with such titles": sum(map(len,conflict)),
            "working titles retained": sum(n["label"] == qs[k]["metadata"]["title"] for k,n in nodes.items()),
            "prompts 20 words or more": sum(len(q["prompt"].split()) >= 20 for q in qs.values()),
            "questions with prerequisites": sum(bool(v.get("resumePrerequisites")) for v in cn.values()),
            "entry IDs with prerequisites": sum(bool(cn[k].get("resumePrerequisites")) for k in entries),
            "entry IDs with no listed prerequisites": sum(not cn[k].get("resumePrerequisites") for k in entries),
        },
        "profile comparisons": {
            "profiles":len(p["profiles"]),
            "base ids covered":len({k for profile in p["profiles"].values() for k in profile}),
            "definitions":sum(profile_diffs.values()),
            "field changes":sum(n for (f,t),n in profile_diffs.items() if f),
            "predicate changes":sum(n for (f,t),n in profile_diffs.items() if t),
            "either":sum(n for (f,t),n in profile_diffs.items() if f or t),
        },
        "source rule counts":collections.Counter(v["rule"] for v in cn.values()),
        "meanings":len(groups),
        "repeated groups":len(dups),
        "members of repeated groups":sum(map(len,dups)),
        "groups with differences":collections.Counter(name for names in differences.values() for name in names),
        "initial alias review groups":len(candidates),
        "as supplied":projection([]),
        "alias review projection":projection(candidates),
        "all repeated projection":projection(dups),
    }

if __name__ == "__main__":
    if "--rows" in sys.argv:
        csv.writer(sys.stdout,delimiter="\t",lineterminator="\n").writerows(rows())
    elif "--groups" in sys.argv:
        for v in dups:
            print(", ".join(v), " | ", ", ".join(differences[v[0]]) or "alias review")
    else:
        print(json.dumps(stats(),indent=2))
