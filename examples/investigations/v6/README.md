# ORCIRA Core · 4.0.0-draft.6

One question can be visited many times. Every visit has its own subject, interval, selected evidence and answer. Other leads can continue when one stops. The case record preserves the visits, decisions and corrections. An investigative route supplies no authorization or case disposition.

This is a local candidate and an implementation report. The [definition](shared/core.definition.json) is separate from the published dataset and the Lab. The [previous qualification](../v5/README.md) stays on its original version.

See the [47 replays and independent navigation trial](trial/README.md) for the evidence review, blinded test and limitations.

## What changed

The pinned draft.5 parent has 607 questions and 1,922 transitions. The earlier study moved 78 recordkeeping questions and 1,056 transitions to the record side and allowed a bounded inventory to start an investigation. The comparison baseline therefore has 529 questions and 866 transitions.

| Decision on those 866 | Routes | Reason |
|---|---:|---|
| Keep the follow-up | 164 | It is a direct next question with a separately supported answer. |
| Require additional evidence or scope | 585 | A match can suggest a lead while leaving a subject, relationship, source or time unestablished. |
| Redirect through the primary search | 48 | A related event cannot substitute for a selected primary record. A matching record may then proceed to validation. |
| Retire the repeated answer | 69 | The preceding No already contradicts the exact hypothesis. Retain the finding, the contrary evidence and any subsequent review. |

Seven additional Yes routes now allow an independent search after a primary match. This yields **522 questions and 804 transitions**. For example, Q1 Yes can open Q8, then Q8 Yes can open Q150. The direct Q1 Yes to Q150 requires a prior independent matching assessment about this exact event, record and interval.

The new graph preserves all 46,157 ordered pairs with a directed path between distinct surviving questions. This upper bound ignores whether a real investigation could satisfy every guard. Direction still matters. A reverse route must have its own guard. Six primary validation links have become the only access from eligible starts to one or more questions. Regression checks exercise each link and reject swapped primary records.

## How to use the checks

1. Load the exact graph version. Use the historical exchange validator and the composition check before [checkRoutes](routing.mjs). The [fixtures](fixtures.mjs) show the order.
2. Supply a review plan independently of the answer. For each visit bind the question, subject fields, time, selected event, record, source family, required context and declared earlier findings with their roles. A transition also binds the selected parent, edge and reason. A linked scope needs an observation in the decision identifying the target event, subjects and interval. A transition can guide a search without proving the target.
3. A resume requires active, scoped matching proof. Every assessment needs fresh direct material examined for its visit. A copied origin cannot support a determinate independent match. Record Unknown if unresolved. Comparator and corroboration answers also require a validation reference. A positive exclusion needs a documented coverage basis. For an inventory, provide a bounded manifest and member test. A complete Yes must account for the identified members.
4. Keep each reasoned join explicit. A path can remain intact after losing a finding. The supplemental validator compares supplied assessment inputs with the separate plan. It requires a new review for unavailable or retired inputs. It does not close a case or overwrite an old answer.

The review plan is a proposed companion check. It does not change the 0.1.0-draft.1 exchange schema. A plan must come from a trusted, separately retained source. The validator cannot determine whether an author omitted a necessary premise from both the plan and the answer. It also cannot authenticate the claimed source, evaluate the truth of free text, or confirm the completeness of an external export. Source family, validation references, coverage declarations and material identifiers are assertions. An independent reviewer must verify their basis.

## A practical decision

Q5 can establish delivery of a message. Q7 asks whether a named file was present on a named system. A transfer manifest relating the message part to that system makes Q7 useful. A filename match alone leaves the relationship open. The primary and host leads may proceed independently. This question is distinct from execution or user interaction.

## Reproduction

Run from the Framework root with Node 24 and Python 3.11 or newer, with Python assertions enabled and the locked dependencies installed.

```sh
npm run check:connections
python3 -B examples/investigations/v6/review.py /tmp/orcira-review
node examples/investigations/v6/challenge.mjs --exchange --out=/tmp/orcira-review
```

The default check rebuilds and compares the artifact, verifies every [review row](review/scenarios.csv), recomputes reachability and exercises the supplemental routing checks. The explicit exchange run additionally validates historical bundles and composition for each route, altered return, maximal fork, resume and a worked join. It checks 1,589 synthetic histories. Subset counts cover eligible selections, without any claim about simultaneous execution or duration.

The CSV contains 866 baseline rows and 55 new IDs. Of the latter, 48 are the replacements and seven are new options. The initial domain review uses provisional recommendations. [Adjudication](review.py) resolves those against the shared graph, prior use and the common evidence rules. Both the supporting examples and counterexamples are synthetic. The per-route prose states what an analyst needs to verify. Automated tests cover common structural and evidence rules, including altered scope and missing support. They do not perform natural-language adjudication of those examples.

## Compatibility and limits

Historical references remain on their original digest. Never change a record's pin to adopt this proposal. Re-evaluate any intended migration from the original sources. The [read-only comparison](history.py) reports changed prerequisites, subject fields and references to the record. Four old negative findings have later review notes at the removed destinations. Preserve those notes. Two reconciliations depend on earlier record context. Preserve those references too. Unknown findings, unsupported cases and supplies of new evidence remain possible. Automatic migration and live deployment are outside this candidate.

Parent SHA-256 · `1aacd8c89992c1caacf57a8fd785014206f138491d965f90867c9a1b3c16acb2`

Candidate SHA-256 · `b1e21203703a9c63a0c9caf8242373304292b4ff984f2ac8a347247693b83f21`
