# Additional public sources

This supplementary inventory is separate from the blinded simulations. No source below was used to create a trial question or key. The numerical check is descriptive and was chosen after inspecting the worksheet. There is no investigation credit.

## Australian notifications

The Office of the Australian Information Commissioner describes [self-reported notifications](https://www.oaic.gov.au/privacy/notifiable-data-breaches/notifiable-data-breach-statistics-dashboard). The [Australian open data catalog](https://data.gov.au/data/dataset/notifiable-data-breaches-ndb-scheme) lists its [July to December 2025 workbook](https://data.gov.au/data/dataset/5781dc17-2ad0-4dd1-bced-01c544943ce3/resource/e14c521b-0966-42cf-849b-0ef1214e8903/download/ndb-data-1-july-2025-to-31-dec-2025.xlsx) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source credit belongs to OAIC. Changes here include a reduced numerical projection, independently summed totals and an explicit note on duplicate cells. No endorsement implied.

The monthly table reconciles to 670 notifications. Of those, 405 appear under malicious or criminal activity. The detailed source table places 253 in its narrower cyber category. The workbook does not connect these rows with individual evidence, revisions or keys. The top three named source groups account for 634. Other and unknown account for 36. Under system faults the parent count is 35. The child values are 8, 27 and another 27 with identical labels in rows 20 and 21 of the fifth worksheet. Summing all three would inflate this category by 27. The source projection records the duplicate and uses the checked parent total. It does not change the source file.

The time-to-identify and time-to-notify tables cover 595 and 609 records respectively across the three named groups. The workbook excludes out-of-range dates. The differences of 39 and 25 from 634 cannot be used to locate individual omissions or recover a paired timeline. Do not estimate ORCIRA time savings, independent incidents or response efficacy from these aggregates.

Recalculate the [projection](data/source.json) with `python3 -B source7.py`. With the original publisher file run `python3 -B source7.py "$WORKBOOK"` to require the pinned digest and reproduce it from the underlying cells. Only the projected aggregate is included.

## External simulation lead

[Síne Doheny, University College Dublin, 2025, Synthetic Incident Response Log Creation with Large Language Models, v1](https://zenodo.org/records/17081556) lists a CC BY 4.0 annotated synthetic response workbook with a separate prompt document. The record and file descriptions were reviewed. Both workbook requests returned HTTP 403. No workbook rows, scenarios or ground truth were inspected or counted. If available for a future calibration, separate process and communications from the underlying evidence, cluster by generating scenario and check training exposure. Prior exposure and shared generators would limit claims of independence. Case management remains outside Core.
