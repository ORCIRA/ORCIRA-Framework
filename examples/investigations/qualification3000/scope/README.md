# ORCIRA Core | Who decides the questions?

[Results](RESULTS.md) · [Registration](REGISTER.md) · [Measures](MEASURES.md) · [Three thousand investigation design](../PROTOCOL.md)

This is the fifth intake design, included in checkpoint 06. The research question is whether a writer's choices can be separated from what someone would think to ask based on the alert alone. The prospective population is 100 new constructed alerts. All remain in the descriptive denominator. No author, planner, reader or adjudicator here acts as a qualification investigator. Holdout eligibility decisions remain provisional. Do not use this material to change the graph.

## Flow

| Phase | Information allowed | What becomes fixed |
|---|---|---|
| Ten authors | One assigned theme each | 100 fictional alerts, dates, subjects and scopes |
| Two nomination panels and a separate measurement panel | Alert only | Three unprompted lists per alert |
| Scope editor | Alert and two masked nominations | Atomic questions and disposition of every nomination |
| Challenger | Same inputs plus edited list | Additional material questions and any holds |
| Authors return | Their own alerts and fixed questions | Exhibits, two corrections, expected answers and proposed minimal proof sets |
| Two language reviewers | Alert, measurement list and fixed questions | Question matches and omitted issues |
| Two evidence readers | First the alert with a list, then the exhibits | Opening relevance, verdict and sufficient proof at each state |
| Two event reviewers | New and earlier examples without keys | Duplication and lineage concerns |
| Two independent adjudicators | First the contested opening issues, then disputed evidence with alternatives in masked order | Rulings and holds |
| Custodian | All locked submissions | Holds on both ends of a possible duplicate, provisional keys and anonymous aggregates |

The two panels of adjudicators must agree on each disputed verdict and at least one identical complete support set per state. A reference can permit multiple sufficient sets. Sharing just one exhibit within two different sets is insufficient. A new challenge to timing or an unresolved issue keeps the case out. This workflow does not allow authors to repair a submission after a ruling. All agents were requested at Extra High reasoning in separate contexts with role-specific instructions. The filesystem is shared. Blindness relies on procedural separation, with no independent access monitor. The submissions and hashes document the work product and its consistency, not every action of a reviewer.

## Public verification

In the extracted checkpoint run the manifest check from the top folder. Then enter `methods/qualification3000/scope`. In the repository start in this folder. Use Python 3.11 or later.

```sh
shasum -a 256 -c *.sha256
python3 -B -m unittest test_scope
python3 -B counts.py
python3 -B diagnostics.py
python3 -B graph_check.py
```

[Counts](data/counts.json) includes anonymous author blocks and complementary partitions. [Estimates](data/estimates.json) includes the 10,000 whole-block draws summarized as empirical limits and the range after omitting each author in turn. [Summary](data/summary.json) records intake, lineage, case-level exclusions, claim-level disputes and digests. [Supplementary tables](data/diagnostics.json) give agreement, miss frequencies, the overlap of exclusion reasons and the association between recognition and generation. They do not influence selection. Null rates are undefined. Empty counts in sparse tables mean zero. [Independent arithmetic](data/recount.json) comes from a separate Node implementation reading original submissions.

## Custodian replay

The protected study material stays separate from this export. The following command reconstructs the intake into a new empty location from submitted files. It also requires the restricted historical inputs and repository with the development archive, Python and Node 24. It never reruns the agents or revises their decisions.

```sh
PYTHONHASHSEED=197 python3 -B verify.py "$SCOPE" "$FIRST" "$RESERVE" "$ELICITATION" "$INDEX" "$FRESH"
python3 -B carry.py check "$FRESH" "$FIRST" "$RESERVE" "$ELICITATION"
```

The inputs in order are this intake, first-stage proposals, initial reserve, previous elicitation, archived name index and a new private destination. The replay recreates the role materials, checks locked openings and digests, repeats pair screening and adjudication logic, compares every output byte with the original and recalculates the redacted tables. Use `node recount.mjs "$SCOPE" data check` to recompute the independent totals directly. An unknown or empty observation cannot supply evidence for a determinate finding.

The public files permit checking the reported arithmetic. They deliberately omit alerts, organization names, individual questions, exhibits, notes, rulings and case-level keys so future analysts can still receive unfamiliar evidence.
