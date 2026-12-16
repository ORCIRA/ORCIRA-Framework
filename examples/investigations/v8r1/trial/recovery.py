"""Separate repeatability, grading drift and recovery on the same 36 facts.

Usage: recovery.py MASK_DIR OUTPUT_DIR. Never pair agents across runs.
"""
from collections import Counter
import csv
import hashlib
from pathlib import Path
import re
import sys

from mask import HERE, PRIOR, PACKETS, load_trial, read, save, verify

GRADES = ("supported", "partial", "abstain", "omitted", "wrong")
GROUPS = {"frozen": ("frozen7", "frozen8"), "old": ("rescored7", "rescored8"),
          "new": ("fresh7", "revised8")}


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def get_grades(folder, count):
    names = [f"g{i}.json" for i in range(1, count + 1)]
    verify(folder / "ratings.sha256", names)
    result = {}
    for index, name in enumerate(names, 1):
        rows = read(folder / name)
        if len(rows) != 16:
            raise ValueError(f"Expected sixteen grades in {name}")
        for row in rows:
            token = row["token"]
            if token in result:
                raise ValueError(f"Duplicate rating {token}")
            result[token] = index, row
    return result


def check_rating(review, submission):
    token = review["token"]
    grades, loc = review["grades"], review["loc"]
    if len(grades) != 3 or len(loc) != 3 or any(g not in GRADES for g in grades):
        raise ValueError(f"Invalid grade list for {token}")
    if not isinstance(review["note"], str) or (set(grades) != {"supported"} and not review["note"].strip()):
        raise ValueError(f"Expected review note for {token}")
    for grade, place in zip(grades, loc):
        if place == "-" and grade != "supported":
            continue
        if not re.fullmatch("[SF][1-9][0-9]*", place):
            raise ValueError(f"Bad location {place} for {token}")
        field = "steps" if place[0] == "S" else "findings"
        if int(place[1:]) > len(submission[field]):
            raise ValueError(f"No {place} for {token}")


def collect(maskdir):
    lookup, batches, evidence, key = load_trial()
    if read(maskdir / "lookup.json") != lookup:
        raise ValueError("Altered mask lookup")
    prior = get_grades(PRIOR / "reviews", 6)
    current = get_grades(HERE / "reviews", 12)
    ratings = []
    for i, cid in enumerate(PACKETS):
        folder = maskdir / str(i + 1)
        if (read(folder / "answers.json") != batches[cid] or
                read(folder / "evidence.json") != [evidence[i]] or
                read(folder / "key.json") != [key[i]]):
            raise ValueError(f"Altered reviewer packet {cid}")
        for submission in batches[cid]:
            token = submission["token"]
            _, agent, cohort = lookup[token]
            batch, row = current.pop(token)
            if batch != i + 1:
                raise ValueError(f"Misfiled grade {token}")
            check_rating(row, submission)
            ratings.append(dict(id=cid, agent=agent, cohort=cohort, **row))
            if cohort == "old":
                old_token = hashlib.sha256(f"orcira82-mask-{cid}{agent}".encode()).hexdigest()[:8]
                batch, row = prior.pop(old_token)
                if batch != i // 2 + 1:
                    raise ValueError(f"Misfiled original grade {old_token}")
                check_rating(row, submission)
                ratings.append(dict(id=cid, agent=agent, cohort="frozen", **row))
    if current or prior:
        raise ValueError("Unexpected grades")
    return sorted(ratings, key=lambda r: (r["cohort"], r["agent"], r["id"])), key


def changes(baseline, original, revised):
    """One proposition, four repetitions per group. Sum AFTER clipping."""
    shortfall = max(baseline - original, 0)
    advantage = max(original - baseline, 0)
    gains = max(revised - original, 0)
    losses = max(original - revised, 0)
    recovered = min(shortfall, gains)
    return dict(shortfall=shortfall, originalAdvantage=advantage, recovered=recovered,
                stillMissing=shortfall - recovered, gainsBeyondShortfall=gains - recovered,
                lostAdvantage=min(losses, advantage), newLosses=losses - min(losses, advantage),
                netChange=gains - losses, aboveBaseline=revised - baseline)


def count_grades(grades):
    counts = Counter(grades)
    return {g: counts[g] for g in GRADES}


def sum_fields(rows):
    return {field: sum(r[field] for r in rows) for field in rows[0]}


def summarize(ratings, key):
    runs, facts, claims = [], [], []
    counts, by_group = Counter(), {}
    previously = {}
    for r in ratings:
        cid, agent = r["id"], r["agent"]
        group = GROUPS[r["cohort"]][agent > "D"]
        run = dict(id=cid, agent=agent, group=group, token=r["token"])
        runs.append(dict(**run, **count_grades(r["grades"]), note=r["note"]))
        by_group.setdefault(group, []).extend(r["grades"])
        for number, (grade, loc) in enumerate(zip(r["grades"], r["loc"]), 1):
            counts[cid, number, group] += int(grade == "supported")
            previously[cid, number, agent, r["cohort"]] = grade
            facts.append(dict(**run, number=number, grade=grade, loc=loc))
    arms = {g: count_grades(grades) for g, grades in by_group.items()}
    if (arms["frozen7"]["supported"], arms["frozen8"]["supported"]) != (136, 120):
        raise ValueError("Original support totals differ from frozen study")
    original, rescored = [], []
    for packet in key:
        cid = packet["id"]
        for number, fact in enumerate(packet["facts"], 1):
            c = {g: counts[cid, number, g] for g in by_group}
            historical = changes(c["frozen7"], c["frozen8"], c["revised8"])
            masked = changes(c["rescored7"], c["rescored8"], c["revised8"])
            original.append(historical)
            rescored.append(masked)
            claims.append(dict(id=cid, number=number, claim=fact["claim"], expected=fact["outcome"],
                               **c, **historical, rescoredShortfall=masked["shortfall"],
                               rescoredRecovered=masked["recovered"], rescoredNetChange=masked["netChange"],
                               freshGap=c["revised8"]-c["fresh7"]))
    # These ARE paired reviews: each frozen and rescored choice concerns
    # precisely the same archived submission. No such pairing for new agents.
    drift = {}
    for arm, agents in (("7", "ABCD"), ("8", "EFGH")):
        pairs = [(previously[cid, n, a, "frozen"], previously[cid, n, a, "old"])
                 for cid in PACKETS for n in range(1, 4) for a in agents]
        drift[arm] = dict(changedGrades=sum(x != y for x, y in pairs),
                          gainedSupport=sum(x != y == "supported" for x, y in pairs),
                          lostSupport=sum(y != x == "supported" for x, y in pairs))
    s = {g: t["supported"] for g, t in arms.items()}
    report = dict(
        grades=arms, frozenComparison=sum_fields(original), rescoredComparison=sum_fields(rescored),
        gradingDrift=drift, freshBaselineDrift=s["fresh7"]-s["rescored7"],
        freshGap=s["revised8"]-s["fresh7"], frozenBaselineDrift=s["fresh7"]-s["frozen7"],
        originalDeficitFacts=sum(r["shortfall"] > 0 for r in original),
        fullyRecoveredFacts=sum(r["shortfall"] > 0 and r["stillMissing"] == 0 for r in original),
        freshDeficits=sum(max(-r["freshGap"], 0) for r in claims),
        freshAdvantages=sum(max(r["freshGap"], 0) for r in claims),
        method=[
            "36 fixed facts, four responses per fact in each group. Only fully supported earns credit.",
            "Frozen grades came from the prior study. Rescored grades use the same archived responses graded alongside fresh ones.",
            "For each fact, clip improved support at the original shortfall against draft.7 before summing. Never pair new investigators with prior ones.",
            "Net change = recovered + gainsBeyondShortfall - lostAdvantage - newLosses. Positive gaps favor revised draft.8.",
            "Fresh baseline drift compares fresh versus rescored draft.7. Frozen baseline drift compares fresh versus originally scored draft.7."
        ])
    return report, claims, runs, facts


def main(maskdir, out):
    ratings, key = collect(maskdir)
    report, claims, runs, facts = summarize(ratings, key)
    out.mkdir(exist_ok=True, parents=True)
    save(out / "ratings.json", [r for r in ratings if r["cohort"] != "frozen"])
    save(out / "recovery.json", report)
    save(out / "claims.json", claims)
    write_csv(out / "recovery-claims.csv", claims)
    write_csv(out / "recovery-runs.csv", runs)
    write_csv(out / "recovery-grades.csv", facts)
    print(report["frozenComparison"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: recovery.py MASK_DIR OUTPUT_DIR")
    main(*map(Path, sys.argv[1:]))
