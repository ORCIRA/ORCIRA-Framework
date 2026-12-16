# Can recorded activity confirm a service outage?

**No.** In this archive, large simultaneous declines in recorded pageviews occurred on seven listed dates and nine matched comparison dates. These observations can establish a change in a particular measure. A conclusion about an outage requires other evidence.

This is a test of evidence handling and numerical comparisons. All reports share one provider cluster. Outages are among the opening group's protected subjects. The entire source remains outside qualification, reserve selection and tuning.

## Data and selection

The [Wikitech incident category](https://wikitech.wikimedia.org/wiki/Category:Incident_documentation) supplied 581 unique incident page paths across three index pages. We used only valid dates at the start of paths. From 2017 through 2025, 377 dated listings collapsed to 351 calendar dates. Twenty-four dates appeared more than once and 106 were adjacent to another indexed day. One date prefix used a nonexistent day in February 2018. We did not repair or substitute it. A listing date can differ from the event time. Related reports can span days. Many reports concern components with little effect on readership.

We reserved 2022 for calibration because the input response and an incident page were inspected before registration. The comparison used the other eight years. Of 296 listed dates, 287 had a unique same-weekday control in the same year, excluding other listings and their immediate neighbors. Nine had no eligible control. Controls could still contain unreported incidents.

The [Wikimedia Analytics API](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/reference/page-views.html) supplied hourly totals for English, German and Spanish Wikipedia for 2016 through 2025, including the prior weeks needed in January 2017. We used all access methods and the user category. [Pageview definitions](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/concepts/page-views.html) concern recorded requests meeting specific conditions. They cannot measure unsuccessful requests, individual experiences or the reason that a person did not visit.

Of 263,016 expected positions, 262,988 had observations and 28 were absent. We compared each observed hour with the median for the same project, weekday and UTC hour over the four preceding weeks. Each gap affected its own comparison and four later references. Of 236,664 project-hour comparisons, 140 remained unresolved. We recorded a strict drop of more than 20% in 4,546 and no such drop in 231,978. No missing count became a zero.

## Paired findings

A positive day required two projects to cross the threshold in the same hour. Two negatives in an hour rule it out for that hour. One positive hour suffices for the day. A negative day requires every hour ruled out. Otherwise the day is unresolved. The rule applies only to this measurement, with no claim about the actual availability of a service.

| Rule | Complete pairs | Listed positive | Control positive | Difference in percentage points | 95% year resampling range |
|---|---:|---:|---:|---:|---:|
| More than 20%, two projects | 282 | 7 | 9 | −0.71 | −4.23 to +2.69 |
| More than 20%, one project | 280 | 69 | 73 | −1.43 | −7.69 to +5.32 |
| More than 20%, three projects | 282 | 2 | 1 | +0.35 | −0.87 to +2.43 |
| More than 10%, two projects | 282 | 41 | 47 | −2.13 | −10.08 to +4.93 |
| More than 30%, two projects | 282 | 0 | 3 | −1.06 | −2.42 to 0.00 |

For the primary rule, one pair was positive on both days, six only on the listed day, eight only on the control day and 267 on neither. Five pairs had unresolved comparisons. Assigning those five in either extreme gives a difference of −2.09 to +1.05 points over all 287 pairs. Excluding adjacent listed dates left 203 pairs with 199 complete, four listed positives and eight control positives. Removing one year at a time gave differences from −1.53 to +0.83 points on the primary comparison. All 10,000 grouped resamples had a defined denominator. Shared traffic, calendar effects, overlapping reference windows, reporting practices and eight year groups limit interpretation. These results cannot estimate detection accuracy.

## What was verified

Two implementations read the original index and time series independently. They agreed on all dates, control assignments, 236,664 primary hourly decisions and five sets of 3,287 daily signals. The two graph versions share a numerical comparator. Testing through both versions therefore checks consistency, with one shared implementation. The independent reference supplied the separate arithmetic check.

Both frozen Core definitions offer the service change and strict comparison questions as direct starts. There is no direct transition between them. We tested their distinction without adding a connection. A change in volume, a strict threshold crossing and a service failure require different proof. Only the numerical comparison passed through the typed observation validators. They accepted 473,328 matching propositions and rejected 473,608 wrong definite answers, including both possible definite answers on every unresolved input. Exact equality, duplicate positions, conflicts, project and time shifts were also exercised with constructed controls.

The comparator trusts values already attributed to a record. In four constructed alternatives per version, a different population, hour, count or evidence gap was internally consistent. All eight passed their own typed checks. Comparing the whole submission with the assertion regenerated from the correct source rejected all eight. The [external check](measures.mjs) illustrates the need to bind a claim to original evidence. It is a research control outside the graph.

## Could another reader reconstruct the finding?

We selected 16 different dates in four deliberately balanced ranges of observed change. Two readers worked separately, with no keys. Each saw the same two questions, a masked record, a withdrawal that left one needed observation unavailable, then a replacement. Eight simulated replacements crossed the threshold. Eight restored the original count with a new reference. These changes never occurred in the historical data as part of this exercise. An independent program reconstructed each original reading, selection rank, distractor, replacement condition and expected answer.

| Per reader | Result |
|---|---:|
| Explicit correct findings with exact current evidence and any required gap and reopening test | 96/96 |
| Unresolved findings with the specified gap and reopening test | 64/64 |
| Reassessed numerical findings after updates | 32/32 |
| Changed final outcomes supported | 8/8 |
| Original outcomes with renewed proof | 8/8 |
| Stale citations or unsupported determinations | 0 |
| Complete packets | 16/16 |

The readers agreed on all 96 answers and evidence records. They shared model ancestry, a prescribed question list and explicit rules. The cause question had the same evidence limitation in every packet. The structured response format supplied the available gap categories. This small check cannot estimate end-to-end reconstruction, spontaneous discovery, transitive reassessment, analyst effort or human performance.

## Sources and rights

[Wikitech contributors](https://wikitech.wikimedia.org/wiki/Category:Incident_documentation) supply the index under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We derived date counts and paired statistics without republishing the index or report text. The [Analytics API access policy](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html) lists CC0 1.0 for the metrics. All calculations used offline snapshots taken on 16 December 2026. Original responses and masked exercises remain outside the export. Hashes establish consistency with the archived edition. The two sources share a provider and provide no independent authentication of a service failure.

[Registered method](REGISTER.md) · [Source register and estimates](data/study.json) · [Typed comparison](data/measure.json) · [Reconstruction design](RECONSTRUCTION.md) · [Reader results](data/audit.json) · [Verification](../separation/README.md)
