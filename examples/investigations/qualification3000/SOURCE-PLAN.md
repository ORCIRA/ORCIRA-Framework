# First independent-event search

Use only the two public index snapshots below. Initial screening may inspect their column formats and missingness. Freeze this plan before linking organizations. Retain aggregate counts, surrogate row numbers and commitments in the research outputs. Do not redistribute names, correspondence, personal information or source rows. An index match is a lead to an event. Two indexes may describe the same self-report. Neither establishes an independent answer key or eligibility for qualification.

* [California Department of Justice](https://oag.ca.gov/privacy/databreach/list) provides a public [CSV](https://oag.ca.gov/privacy/databreach/list-export) of sample notices. The reporting organization may differ from the affected organization. Saved at the 15 December 2026 cutoff, SHA-256 f5f9a884e90d7b1ae4fca145c7007b3047cb2d35dccb1b0b73f2dd4f5a4f89e1.
* [Washington Attorney General](https://data.wa.gov/Consumer-Protection/Data-Breach-Notifications-Affecting-Washington-Res/sb4j-ca4h) supplies fields derived from notifications. The earlier study inspected aggregate counts. Dated public JSON response SHA-256 562a076077cdb0a363c7ff1f2fcc013df3c31b10c83068a1fe03a9632c9b360c.

Use the normalized reporting organization and an exact shared event date as a conservative linkage proposal. Normalize Unicode and case, punctuation, whitespace and common trailing corporate suffixes. Do not fuzzy-match. Require exactly one candidate on each side before shortlisting. Exclude impossible or incomplete Washington event intervals, dates still in the future, missing report dates and reports more than 90 days apart. Keep the two cyber-related Washington categories. Flag known common exposure dates separately. To reduce repeated events, link any proposals that share an organization or event boundary and retain at most one representative per connected component. This deliberately risks merging unrelated events. Report sensitivity to shared-date grouping. Within clusters use SHA-256 ordering of the two source row ordinals and a fixed study prefix. Queue the first 100. Keep the entire two-register source family out of the final 500.

Before any trial, verify the underlying event boundaries, source permissions, shared provider or campaign, exposure to previous studies, available original evidence, and an independently reviewable key. A regulatory submission is not automatically a technical record. Missing or inconclusive checks retain zero credit. Never infer responsibility, personal identity, intent or a technical event from these fields alone.

## Retrieve the public indexes

The file names refer to a local research directory. A live response may have changed. A new revision requires a new protocol and linkage audit. This stage uses the original, restricted local snapshots.

```sh
curl -fsSL 'https://oag.ca.gov/privacy/databreach/list-export' -o ca.csv
curl -fsSL -G 'https://data.wa.gov/resource/sb4j-ca4h.json' \
  --data-urlencode '$select=name,id,datestart,dateend,dateaware,datesubmitted,databreachcause' \
  --data-urlencode '$limit=5000' --data-urlencode '$order=id ASC' -o wa.json
```
