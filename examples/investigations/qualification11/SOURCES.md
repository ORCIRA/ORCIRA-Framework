# Measurement methods and incident sources

Review date 15 December 2026. Counts refer to particular editions. An independent investigation requires a distinct event, evidence sufficient to assess what is knowable and a defensible external key. Do not sum the rows of this register. Simulations, prompts, reports, alerts and incidents have different denominators.

## Published methods

The [FIRST Metrics for CSIRT Services v1.1, §6.2](https://www.first.org/global/sigs/metrics/metrics_csirt_services_framework_v1-1) provide operational definitions. Apply the specific formula only to eligible records. A blank is unmeasured. Percentages below use 100 times the stated ratio.

| FIRST | Denominator and numerator or statistic | How to use it here |
|---|---|---|
| 6.2.1.1 triage | Expert-confirmed policy errors among triaged incidents | Requires local policy and expert review. Exclude from Core scoring. |
| 6.2.2.1 source quality | Sources validated for accuracy among sources used | Requires external validation. Citation or checksum alone is insufficient. |
| 6.2.2.2 custody | Sources meeting a stated integrity baseline among sources used | Requires a defined baseline and assessment. Replay hashes alone cannot establish custody. |
| 6.2.2.3 context | Incident records carrying contextual data among incident records | Synthetic analogue by condition. An attached source reference counts once per case. Score sufficiency separately. |
| 6.2.3.1 overdue work at closure | Count unresolved tasks at closure | Case management falls outside Core. Track unresolved investigative obligations separately. |
| 6.2.3.2 duration | Median time to complete tasks | Requires start and completion records. Assessment counts measure work only. |
| 6.2.4.1 and .2 cause | Root cause duration and fraction of incidents with unidentified cause | Use eligible real records if available. Keep duration descriptive. No penalty for defensible uncertainty. |
| 6.2.5.2 correlation | Incorrectly linked incidents among correlated incidents | Requires reviewed links between incidents. Context changes inside one investigation are different. |

[NIST SP 800-55 Vol. 1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) §§3 and 4 guides the distinction between implementation, effectiveness, efficiency and impact. Preserve scope, owner, unit, numerator, denominator, collection method, limitations and validation for each version. Use [Vol. 2](https://csrc.nist.gov/pubs/sp/800/55/v2/final) to review changes over time. The benchmark maintainer freezes inputs and runs these indicators per candidate. An independent reviewer checks the keys, disputed ratings and exclusions. Separate downstream impact such as risk reduction from trial accuracy.

[NIST SP 800-61 Rev. 3](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r3.pdf#page=36) RS.AN-03, -06, -07 and -08 motivate reconstructing sequences and causes, preserving what was done, tracing the provenance and integrity of data and validating incident scope. [NIST AI RMF 1.0](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf#page=34) MEASURE 1.3, 2.1, 2.3 and 2.5 motivate independent assessment, representative tests and explicit limits on generalization.

Relevant ISO/IEC public abstracts include [27041](https://www.iso.org/standard/44405.html) on method suitability, [27042](https://www.iso.org/standard/44406.html) on interpretation and independent replication, [27043](https://www.iso.org/standard/44407.html) on investigations and [27004](https://www.iso.org/standard/64120.html) on measurement. This research makes no certification claim. ORCIRA selects its own targets. [Kersten et al., SOUPS 2023](https://www.usenix.org/system/files/soups2023-kersten.pdf#page=10) provide a useful comparison design for structured triage. Results from a different setting cannot set our pass marks.

### Statistical limits

For a fixed number n of independent, representative, equal-risk observations with zero failures, the one-sided exact 95% upper failure probability is 1 − 0.05^(1/n), from the [binomial distribution](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm). To get below 5%, 1% or 0.1% requires respectively 59, 299 or 2,995 failure-free observations under those assumptions. At 2,500 the bound is 0.120%. Count eligible cases with at least one opportunity for the particular failure. Do not use the 180 correlated answer opportunities or selected pilot cases for this inference. Freeze the test size in advance. Repeated looks, correlated families and selection after failures require a different design.

## Inputs used or inspected locally

Input digests in data.sha256 freeze these projections. Their checks validate the saved tables. Rebuilding upstream groupings from raw records is separate work. Preserve original licenses with any distributed extracts.

| Source | Evidence in this review | Appropriate use and limits |
|---|---|---|
| [Microsoft GUIDE v2](https://www.kaggle.com/datasets/Microsoft/microsoft-security-incident-prediction) and [dataset paper §7.2](https://arxiv.org/html/2407.09017v1#S7.SS2) | Earlier screen of 4,147,992 test rows grouped by organization and incident. Recounted 97 weighted signatures representing 303,220 groups. The 10,000-group panel across 379 organizations is nested. | Initial topic screen predates draft.11. Narrow uses the earlier Impacted-only mapping. Recomputed summary fields from 18,599 alert groups carrying 134,934 evidence rows. External incident grades cannot score detailed findings. CDLA Permissive 2.0 included in data. |
| [VERIS Community Database contributors](https://github.com/vz-risk/VCDB/tree/2c5d47e91c646725835bc9f7bec5b810627561ad) | Previous eligibility screen found 5,664 reports and 5,663 master IDs. Recounted 2,500 distinct source hashes across 366 patterns. | Deliberately varied panel. The first 1,000 are nested. No population weights. Adapted labels, summary features and counts including derived VCDB outputs are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). No narratives included. |
| [NIST CFReDS layouts](https://cfreds-archive.nist.gov/FileCarving/ImageLayouts.htm) and [reference files](https://cfreds-archive.nist.gov/FileCarving/TestFiles/index.html) | Rechecked 186 metadata pairs from 31 files and six layouts. | Length comparisons only. Repeat layouts share files. No claim of recovery or incident resolution. |
| [ExCyTIn legacy prompts](https://huggingface.co/datasets/anandmudgerikar/excytin-bench/tree/8bc9ce1f97f8a6880c815dfba76d88651ddb761a/questions) | Counted 16 files at commit 8bc9ce1. The eight incident IDs occur in both the 418 training and 589 test records. One blank test prompt. Zero exact normalized matches within the same incident across splits. | Public benchmark for calibration. Different text does not make an event unfamiliar. Only counts and hashes retained. [Data card](https://huggingface.co/datasets/anandmudgerikar/excytin-bench) identifies CDLA Permissive 2.0. Follow the [research guidance](https://github.com/microsoft/SecRL/blob/main/TRANSPARENCY_DOC.md). |
| [Washington Attorney General](https://data.wa.gov/Consumer-Protection/Data-Breach-Notifications-Affecting-Washington-Res/sb4j-ca4h) | New aggregate of 1,723 notifications including 1,234 categorized as cyberattacks. Of those, 1,133 have a start date and 1,099 have an end date. | Coverage of report fields. These marginal counts do not identify the intersection or unique events. No respondent data retained. |
| [UK ICO](https://ico.org.uk/action-weve-taken/complaints-and-concerns-data-sets/data-security-incident-trends/) | Earlier aggregate, 2019 Q1 to 2026 Q3. 237,713 rows collapse to 89,591 report references, including 22,167 cyber. | Use references, preserve ranges. [An ICO example](https://ico.org.uk/media2/apkg0n03/q2-performance-annex-20251110.pdf#page=11) shows how thousands of filings can describe one event. |
| [France CNIL](https://www.data.gouv.fr/datasets/notifications-a-la-cnil-de-violations-de-donnees-a-caractere-personnel) | Earlier aggregate, May 2018 to June 2026. 49,386 notifications, no unique notification identifier. | Two processor incidents account for 11,635 notifications per the source note. Cannot infer event count by dropping identical rows. |
| [Maryland GoTech](https://cybereventsdatabase.org/) | Earlier dated export, 18,023 event rows through October 2026, 16,124 distinct substantive descriptions. | Useful for impact diversity. Coverage and collection change over time. Preserve export date, terms and hash. |

The GUIDE alerts projection retains group ordinal, local item ordinal, row count and whether the saved Impacted list is nonempty. The prior groups.json digest was 47cf41b2ee55bdb11ad46ae004be24a533846825e4db80d15c03e6ed6784c66e. The two projections share a source, so matching them checks the transformation only.

Optional fresh checks from the source directory require network access. Output changes on a live regulator feed are expected. The benchmark script reads public JSON in memory, retains only counts and hashes, and normalizes prompt text by case folding and whitespace.

```sh
python3 -B benchmark_inventory.py /tmp/orcira-excytin-counts.csv
cmp /tmp/orcira-excytin-counts.csv data/excytin.csv
curl -fsSL -G 'https://data.wa.gov/resource/sb4j-ca4h.json' \
  --data-urlencode '$select=databreachcause,count(*) as notices,count(dateaware) as awareness,count(datestart) as starts,count(dateend) as ends,count(datesubmitted) as submitted,count(washingtoniansaffected) as affected' \
  --data-urlencode '$group=databreachcause' --data-urlencode '$order=notices DESC'
```

## Additional sources for staged admission

These are leads based on publisher documentation. No new end-to-end investigation has been credited from this list. Check current access, rights, leakage and key quality before admission. Use only authorized defensive records. Keep public solutions away from investigators.

| Candidate | What it could add | Constraint |
|---|---|---|
| [Microsoft ACESEvals](https://github.com/microsoft/ACESEvals#available-domains) and [ExCyTIn paper](https://proceedings.mlr.press/v306/wu26bd.html) | Publisher lists 599 latest test prompts. Paper describes 7,542 generated questions. | Separate editions, overlapping scenarios. Never add them to the legacy panel as distinct incidents. |
| [NIST Data Leakage](https://cfreds-archive.nist.gov/data_leakage_case/data-leakage-case.html) and [second CFReDS case](https://cfreds-archive.nist.gov/Hacking_Case.html) | Two simulations, 91 numbered prompts with public solutions | Calibration with public keys. |
| [AuditBench](https://github.com/aanand300/auditlogsbench) | 51 selected log windows with keyed fields and benign comparisons | Remove label-bearing filenames. Check redistribution terms. |
| [SIABench](https://github.com/llmslayer/SIABench) | 25 scenarios, 229 questions | [Third-party access conditions](https://github.com/llmslayer/SIABench/blob/main/SIA_Dataset/SIA_Dataset.md). Public answers. |
| [CMU CERT](https://www.sei.cmu.edu/library/insider-threat-test-dataset/) | Synthetic actors, background activity and keys | [CC BY 4.0](https://kilthub.cmu.edu/articles/dataset/Insider_Threat_Test_Dataset/12841247/1). Separate hidden actor truth from what the investigator can establish. |
| [AIT alerts](https://zenodo.org/records/8263181) and [logs](https://zenodo.org/records/5789064) | Eight related scenarios in two representations | Same underlying incidents. CC BY 4.0 alerts and CC BY-NC-SA 4.0 logs. |
| [Splunk BOTS v3](https://github.com/splunk/botsv3) | Archived exercise with a separate question set | Keep product specifics outside Core. Check data and software terms separately. |
| [Digital Corpora](https://digitalcorpora.org/corpora/scenarios/obtaining-solutions/) | Scenario evidence | Access to keys is limited. Hold until a lawful independent key is available. |
| [EuRepoC](https://zenodo.org/records/14965395) | 3,416 incidents in v1.3.2 for 2000–2024 | Selective public-interest sample. CC BY-NC 4.0. |
| [Privacy Rights Clearinghouse](https://privacyrights.org/data-breaches) | Publisher distinguishes breach events from multiple notifications | Licensed bulk access. Use aggregate coverage only pending rights. |
| [US HHS](https://www.hhs.gov/sites/default/files/breach-report-to-congress-2024.pdf#page=2) | 742 large reports received in 2024 | Count dates received separately from occurrence dates. |
| [Temple CARE CIRA](https://sites.temple.edu/care/cira/) | 2,291 records in v12.16 | [Request and reuse restrictions](https://sites.temple.edu/care/data-request-form/). Excluded pending access. |
| [CSIS](https://www.csis.org/programs/strategic-technologies-program/significant-cyber-incidents) | Strategic or high-loss incidents | Highly selected narratives. Check rights and corroboration. |

Favor cases that provide time-ordered evidence, alternate explanations, changed facts and independent answer keys. Record the original event and family IDs, source revision and digest, collection conditions, license, evidence completeness, overlap risk and permitted use before assigning any case to calibration, development, validation or the final reserved test.
