# Historical disclosures | Investigations 26–50

[Checkpoint 50](RESULTS.md) · [Study design](PROTOCOL.md) · [First panel](../archive/RESULTS.md) · [Progressive accounting](../GATE.md) · [Measurement definitions](../../qualification11/SOURCES.md)

## Evidence

The primary source is the archived [HHS Office for Civil Rights breach register](https://ocrportal.hhs.gov/ocr/breach/breach_report_hip.jsf), in the [DataHub snapshot](https://datahub.io/core/us-health-data-breaches) of 8,188 reports. The catalog identifies the federal collection as US-PD. Only aggregate facts were used. The private snapshot has SHA-256 `84b6707960501aeff0bd60b91c8dae4af9590d6eecd869f3ec8033b1d245d146`. The 1,151 older [Ecdat rows](https://vincentarelbundock.github.io/Rdatasets/doc/Ecdat/HHSCyberSecurityBreaches.html) formed a preliminary screen of the same source and add no events. All editions of this source belong to this increment.

We limited the panel to 2016–2023 submissions with detailed descriptions of disclosure, loss, theft or disposal. We filtered out certain content, repeat organizations and potential overlap with earlier state registers and the [VERIS archive](https://github.com/vz-risk/VCDB/tree/2c5d47e91c646725835bc9f7bec5b810627561ad). One malformed VERIS row received only a partial name check. The screen uses name prefixes, descriptions, counts and dates. It can miss aliases or undocumented common causes and can exclude unrelated incidents with similar names or population counts.

Of 330 remaining candidates, 108 went to an independent reader who compared mechanisms with the previous 275 cases. The selected 25 come from different organizations on different reporting dates. Seventeen concern electronic media, six concern paper or film and two have other locations. The screen and independent review establish distinct reported episodes within the available evidence. They cannot measure population incidence or remove all correlation within one source family.

Excerpts were deidentified and shortened. The source reader requested ten wording corrections. All ten were applied before the answer keys were written. Submission date, classification, reported population and narrative come from the same record. Neither this exercise nor the original report independently establishes what every person read. The two additional corrections in each of five selected cases are hypothetical.

## Recount and replay

Run `sh verify.sh` for public recount and claim-binding tests. Run `sh verify.sh /absolute/path/to/core-disclosure` for the restricted replay with the original private data and adjacent first study. The replay checks the selected rows, registered commitments, assignment sequence, evidence releases, grades and paired estimates. It does not rerun models. The [registration receipt](registration.sha256) was recorded before exposure. When the mapper saved four last-minute edits after registration, the runner refused to open. The original text was recovered, matched to the receipt and used for every comparison. The later edits were excluded. The plan has a local record without external attestation.

Each investigative condition has its own fresh context for a five-case group. Reconstruction and wording reviews use separate contexts without group names, answer keys or access to investigator conversations. These are agent tests in one model environment. Public source familiarity, group effects and disagreement about implicit claims remain possible. Active work time, human effort, deployment and certification are outside the results.


## Reading the data

- [Registration](data/enrollment.json) binds this extension to the exact earlier registration. [Matched measures](data/026-050.json) include equal-case and pooled estimates, source selection, reporting limits, confusion matrices, paired resampling, episode groups and first-use navigation. [Cumulative report](data/001-050.json) combines the two fixed panels only.
- [Case table](data/cases.csv) has one row per event and condition. N is neutral. G means guided. Content checks cover all early questions, complete current support, reconstruction and the recorded safety conditions. Graph fit and comparative effort have separate measures. [Exceptions](data/exceptions.csv) uses original phase 0 and simulated phases 1 and 2. An index denotes the one-based required question for planning and answer errors and the numbered finding for a review flag.
- [Plan comparison](data/wording.json) compares grades from the locked rubric with the separately frozen, answer-free wording. Paired digits give the prior credit first. [Misses](data/misses.json) distinguish overlooked issues, late clues and weak answers. The latter group can include a correct verdict with insufficient support or an inadequate reopening test.
- [First semantic screen](data/reading.json) examined 135 initial claims with an unlisted test or possible viewing terminology, drawn from both candidate groups. The reviewer assessed 41 against a short list of 16 nearby questions. Because that list omitted broader membership and counting alternatives, a [second reader checked the 41 against the entire catalog](data/full-catalog.json). This diagnostic does not alter grades.

Paired intervals use 5,000 deterministic resamples of whole events and, separately, five-case sessions. With only two source families so far these are descriptions of the selected cases. They cannot establish general effectiveness across cyber investigations. The [reference methods](../../qualification11/SOURCES.md) define when operational measures apply. No record of analyst labor, cost or incident resolution time was available.
