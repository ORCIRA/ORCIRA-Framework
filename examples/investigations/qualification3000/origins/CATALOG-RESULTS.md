# Why notification numbers are a poor incident count

The [Massachusetts notification index](https://www.mass.gov/lists/data-breach-notification-reports) lists the [2025 table](https://www.mass.gov/doc/data-breach-report-2025/download). Our [source plan](CATALOG.md) keeps this edition outside qualification. Only aggregate calculations and the edition fingerprint are shared. An entity reporting twice could have two unrelated events. Equally, a single underlying event could span many different institutions.

| Observed in 221 pages | Count |
|---|---:|
| Numeric strings matching the identifier pattern anywhere in the text | 2,199 |
| Numbered table rows, each with a different number | 2,198 |
| Rows containing only a number and dashes | 2 |
| Populated notifications with an independently matched number, reporting date and name text | 2,196 |
| Distinct reporting days | 301 |
| Reporting names after folding case and whitespace | 1,923 |
| Reporting names after also normalizing Unicode and punctuation | 1,912 |
| Independent investigations established from this index | 0 |

[Extraction](catalog12.py) used PyMuPDF 2.2 to locate all ten columns on every page. A separate pypdf 7.4.0 text read initially found an extra number within the third column on page 164. For cross-checking, require the number adjacent to a reporting date or a full row of placeholders. Pages 104 and 145 contained a placeholder each. The two readings then agreed on every identifier and date in row order. All 2,196 populated name strings could be located within their respective text ranges after ignoring whitespace and case. This checks extraction, not the truth of a report.

After simple folding, 77 names recur, with 273 report rows beyond their first occurrence and a maximum of 45 reports for a single name. There are 42 repeated name-and-day groups and 61 additional records in those groups. The second normalization gives 80 recurring names, 284 reports beyond the first, 43 repeated same-day groups and 62 additional reports. [Aggregate results](data/catalog.json) show why neither name grouping nor unqualified row counting can stand in for event-level review. The table cannot supply the original evidence, independent support sets and staged corrections this study needs. No names, contact data, affected-person counts, row-level records or PDF are included in the package.
