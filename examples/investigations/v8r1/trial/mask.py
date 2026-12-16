"""Build twelve blind review packets from sealed original and rerun responses.

Run mask.py OUTPUT. Hand each reviewer only their own numbered directory.
The lookup and reproducible shuffle seed belong to the study coordinator.
"""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "v8/trial"
PACKETS = [f"P{i:02}" for i in range(1, 13)]
AGENTS = "ABCDEFGH"
# Generated once before inspecting the rerun. This makes relabeling and order
# reproducible, not secret. Reviewers are isolated by instructions.
SEED = "d21967617fcd549a68263fa3a9066cd4"


def read(path):
    return json.loads(path.read_bytes())


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def verify(path, required):
    seen = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if name in seen or hashlib.sha256((path.parent / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Duplicate or changed file in {path}: {name}")
        seen.add(name)
    if not seen.issuperset(required):
        raise ValueError(f"Incomplete manifest: {path}")


def mask(item):
    # Same information as the prior study, including uncertainty and member rows.
    # No route, step basis, author, arm, cohort or handoff metadata.
    trimmed = {k: item[k] for k in ("claim", "a", "refs", "gap", "reopen") if k in item}
    if "rows" in item:
        fields = ("member", "time", "a", "refs", "basis")
        trimmed["rows"] = [{k: row[k] for k in fields if k in row} for row in item["rows"]]
    return trimmed


def load_trial():
    inputs = PRIOR / "inputs"
    verify(inputs / "frozen.sha256", ["key.json", "task.txt", "evidence.json", "protocol.md"])
    evidence, key = (read(inputs / (name + ".json")) for name in ("evidence", "key"))
    if any([p["id"] for p in rows] != PACKETS for rows in (evidence, key)):
        raise ValueError("Expected the original twelve packets, in order")
    if any(len(p["facts"]) != 3 for p in key):
        raise ValueError("Expected exactly three reference facts per packet")
    lookup, batches = {}, {cid: [] for cid in PACKETS}
    for cohort, src in (("old", PRIOR), ("new", HERE)):
        source = src / "observations"
        verify(source / "submissions.sha256", [a + ".json" for a in AGENTS])
        for agent in AGENTS:
            submissions = read(source / (agent + ".json"))
            if sorted(r["id"] for r in submissions) != PACKETS:
                raise ValueError(f"Missing, duplicate or unexpected submission for {agent} ({cohort})")
            for run in submissions:
                cid = run["id"]
                token = hashlib.sha256(f"{SEED}/{cohort}/{cid}/{agent}".encode()).hexdigest()[:12]
                if token in lookup:
                    raise ValueError("Blind token collision")
                lookup[token] = [cid, agent, cohort]
                batches[cid].append(dict(id=cid, token=token, steps=list(map(mask, run["steps"])),
                                         findings=list(map(mask, run["findings"]))))
    for rows in batches.values():
        rows.sort(key=lambda r: r["token"])
    return lookup, batches, evidence, key


def make(output):
    lookup, batches, evidence, key = load_trial()
    for index, cid in enumerate(PACKETS):
        target = output / str(index + 1)
        target.mkdir(parents=True, exist_ok=True)
        save(target / "answers.json", batches[cid])
        save(target / "evidence.json", [evidence[index]])
        save(target / "key.json", [key[index]])
    save(output / "lookup.json", lookup)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: mask.py OUTPUT")
    make(Path(sys.argv[1]))
