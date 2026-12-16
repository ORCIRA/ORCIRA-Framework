# Canadian breach reports as a sampling check

The [Office of the Privacy Commissioner of Canada, 2025–26 annual report](https://www.priv.gc.ca/en/opc-actions-and-decisions/ar_index/202526/ar_202526/) gives two tables numbered 5 in its statistical appendices. One covers federal institutions reporting under the Privacy Act. The other covers business sectors under PIPEDA. The [numerical projection](data/opc-tables.json) retains just the six integer count columns in published order for 25 institution rows and 21 sector rows plus both published totals. Read blank cells and dashes as zeros only after checking that each row and column reconciles. Rounded percentages and narrative labels do not enter the calculation.

| Reports | Total | Loss | Other | Theft | Unauthorized access | Unauthorized disclosure |
|---|---:|---:|---:|---:|---:|---:|
| Federal institutions | 451 | 335 | 0 | 8 | 57 | 51 |
| Businesses | 696 | 13 | 8 | 21 | 542 | 112 |
| Combined | 1,147 | 348 | 8 | 29 | 599 | 163 |

An unauthorized access share of 599/1,147 (52.2%) conceals the 12.6% federal and 77.9% business shares. Giving the two reporting regimes equal weight changes the estimate to 45.3%. Total variation distance, half the sum of the five absolute differences in category shares, is 0.724. These distributions describe notifications under different reporting conditions. They cannot establish the incident mix facing a particular SOC.

One federal institution accounts for 311/451 reports. Omitting that institution in a sensitivity calculation moves the loss share from 335/451 (74.3%) to 38/140 (27.1%). A federal row identifies an institution, while a business row groups a sector. They are different sampling units. Keep future results stratified by origin, event family and reporting environment, and identify concentrated sources before generalizing.

Run `python3 -B opc.py` to recalculate [the summary](data/opc.json) and compare the saved projection hash and published totals. This source is for descriptive arithmetic only. No personal data, reports, individual cases or raw evidence were imported. Publication of tables does not confer permission to repurpose incident files. Keep the source outside blind qualification. There are no usable episode-level keys, timing histories, independence reviews or qualifying attempts here.
