# Level 2 · 100 incident patterns

A type here is one **set of named VERIS action varieties** in an eligible incident report. One report contributes to exactly one set. The set has no assumed order or causal meaning. This yields a reproducible test population. A particular SOC, year or industry can have a very different mix.

## Ranking

The [aggregate ranking](ranking.json) is adapted from the [VERIS Community Database](https://github.com/vz-risk/VCDB/tree/2c5d47e91c646725835bc9f7bec5b810627561ad). Credit goes to the VCDB contributors. The adapted counts, labels, year distributions and their exports are provided under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Source license](https://github.com/vz-risk/VCDB/blob/2c5d47e91c646725835bc9f7bec5b810627561ad/LICENSE.txt). The fictional cases are authored exercises. No incident narrative or named source organization was imported into them.

1. Count the 11,730 validated JSON files in the pinned archive. Normalize the incident identifier by trimming and lowercasing. There are 11,525 distinct IDs. Exclude all 36 IDs with multiple rows so no revision is chosen arbitrarily.
2. Exclude 114 further IDs without confirmed incident status or marked ineligible. Ignore physical and environmental categories, and discard unspecified varieties. Retain category and variety together for error, misuse, social, hacking and malware. Where a specific backdoor or C2 malware label exists, remove the overlapping generic label. If hacking, malware and social categories are absent, require a digital asset or listed digital storage medium. The [extractor](rank.py) spells out the exact tests. This excludes 5,711 additional IDs.
3. Group the remaining 5,664 reports from 1995 through 2026 into 366 combinations. Rank by descending count, then by the sorted category and variety strings. The first 100 cover 5,353 reports (94.5%). At the cutoff 83 patterns rank above three reports each. Twenty patterns tie with three each. Positions 84 through 100 are the first 17 of that tie. Rows 101 through 103 are equally frequent.
4. Keep time concentration visible. All 747 reports in the second pattern come from 2023. Restricting to 2024 through 2026 leaves 688 reports and 75 patterns. The all-years top 100 includes 39 of these 75 and covers 650 of those reports. Ransomware alone leads that recent subset with 144. Different IDs can reflect linked events. The database is public reporting with incomplete coverage, including a partial last year.

With a local copy of the [pinned archive](https://codeload.github.com/vz-risk/VCDB/tar.gz/2c5d47e91c646725835bc9f7bec5b810627561ad), reproduce all 366 rows from the Framework root.

```sh
python3 -B examples/investigations/v5/level2/rank.py /path/to/VCDB.tar.gz > /tmp/orcira-ranking.json
cmp /tmp/orcira-ranking.json examples/investigations/v5/level2/ranking.json
```

## What was tested

Five AI authors each wrote 20 [fictional investigations](cases.json) using the Core and the frequency labels. Two additional AI reviews checked claims, constraints and evidence. The authors saw the available routes. No blind test or field accuracy claim follows from this exercise.

Each row supplies a rank, title, bounded question, steps and limitations. A step stores the question ID, earlier parent step number (zero for the first visit), outcome, observation and positional bindings in definition order excluding subject and time. The [replay](replay.py) derives a subject and uses 08:00 to 10:00 UTC on 12 January 2026. Each case gets a separate handoff that cites all prior findings. Frequency labels supply no findings. The substantive answer is the last assessment before handoff.

- There are 413 substantive assessments and 100 inventory reviews. The 100 cases select 313 transitions with 51 branching decisions. Each of the 100 histories passes the exchange, composition, route and case checks. Omitting a finding from either handoff index fails.
- The records contain **83 distinct sequences of selected transition IDs** in decision order. Including each visit's ID, parent and answer distinguishes 92 histories because a leaf answer can differ. Separately, the union contains 92 distinct transition IDs.
- Final findings are 34 yes, 50 no and 16 unknown. Across all visits, 31 cases retain at least one unknown. These are authored outcomes. A valid handoff can preserve incomplete findings.
- Twelve patterns raise related questions with no dedicated test in this draft. Physical custody affects ranks 8, 21, 44, 69 and 96. Disposal affects 23. Inducement affects 22 and 97. Use of remembered information affects 25, 27, 50, 95, 96 and 97. Categories overlap. These scope flags are judgments about additional claims, separate from the answer to each selected question.

A useful next trial is to supply unfamiliar evidence without routes, ask analysts to distinguish a record from a proven event and measure supported answers, missed leads and disagreement. Add device custody and disposal examples before deciding on a physical evidence profile. Leave intent and inducement unresolved when only technical activity is evidenced.
