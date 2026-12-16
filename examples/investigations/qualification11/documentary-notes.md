# What the stored tables support

The tables contain 12,686 rows across three different tasks. Each row exercises the pinned draft.11 `checkMeasure` once per possible answer. The program asserts that only the expected answer passes on the supplied facts. The experimental changes below are separate controls. The counts describe checks of these tables and cannot establish incident verdicts, independent investigations, source authenticity or analyst accuracy.

| Local input and test | Yes | No | Unknown |
|---|---:|---:|---:|
| Microsoft GUIDE, more than one alert group in the incident group | 1,106 | 8,894 | 0 |
| NIST CFReDS, reference length greater than the listed fragment total | 30 | 129 | 27 |
| VCDB, populated `count_field` indicator in the sample row | 2,500 | 0 | 0 |

**GUIDE.** The comparison uses the archived `alerts` count against a threshold of one. Replacing the count with `rows` and declaring the unit as rows caused rejection in all 10,000 groups. Keeping the alert labels on the substituted value would flip 8,494 answers. The checker accepted every one of those changed answers. A reviewer needs to trace the quantity back to its source column. The qualification harness recounts the separate per-alert projection and catches all 8,494 substitutions. Both projections come from the same export. Shared upstream errors can survive. This control adds no authentication to draft.11 itself.

**NIST.** The program sums `fragment_bytes` for each usable layout and file pair. It compares the sum with the saved `reference_bytes` length. All 129 No answers were exact ties. Six missing labels and 21 other flagged rows remain unresolved. The adapter preserves those exclusions from the table. The checker rejects both definite answers for each unresolved input. Widening the fragment range across the reference also rules out both definite answers for all 159 usable pairs. The archived equality labels and deltas serve as a consistency check after the comparison. No media was accessed. Matching lengths cannot establish byte identity or recovery.

**VCDB.** Coverage extends to one stored indicator cell in the two-column projection of `case` and `count_field`. Its revision uses the SHA-256 digest of the ordered JSON pairs. The indicator reports whether a count key appeared upstream. All 1,187 false values are populated cells. The table cannot establish the underlying numeric totals. For all 2,500 rows a changed revision was rejected, replacing the cell with a blank supported absence under complete coverage, and incomplete coverage of that blank supported neither definite answer.

The one-second interval in 2000 is a synthetic clock required by the measure interface. It carries no collection or event time. Unknown uses the explicit unresolved input. The program exercises two typed measures directly, without graph traversal, a full exchange submission or human review.

## Run offline

In the qualification11 source folder run `sh reproduce.sh /tmp/orcira-table-replay` with a fresh destination. The Python harness verifies file digests and reconstructs per-group alert counts, row totals and impact-marker totals from alerts.csv. It passes the verified summaries and counts to the Node program in a temporary file. A mismatch stops the run.
