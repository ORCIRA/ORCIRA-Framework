# ORCIRA draft.8.1 handoff study

**Keep draft.8.1 frozen while people try it.** AI readers could verify the selected facts. They sometimes silently filled gaps in the previous investigator’s account. The most useful next test is whether a new analyst knows exactly what remains open and can resume work without calling the sender.

This is a local research snapshot dated 15 December 2026. Human participation is pending. The junior and senior labels describe instructions given to AI. All readers, investigators and reference coders used separate contexts of the same model family. Six new fictional incidents were prepared for this test. Their exhibits are synthetic. No production cases, real participant data or live deployments are included.

## What happened

Each case had three independent investigations and three readings per investigation. A separate reviewer coded what each handoff actually said. The evidence key and handoff interpretation answer different questions. “Unknown” means an explicit unresolved question. “Unstated” means the record did not address that precise question.

| Author instructions | Records cleared | Explicit on all three questions | First readings that matched the record | Verified answers with sufficient citations | Median visits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Junior-style AI | 6/6 | 5/6 | 51/54 | 54/54 | 12 |
| Senior-style AI | 6/6 | 5/6 | 51/54 | 54/54 | 13 |
| Autonomous AI | 5/6 | 4/6 | 48/54 | 54/54 | 13.5 |
| Combined | 17/18 | 14/18 | 150/162 | 162/162 | 13 |

Across reader styles, each group matched 50/54 on reconstruction and 54/54 on verification. These are repeated observations of the same six cases. Differences between styles do not establish relative performance.

- **Recovering the record.** Reference coders found 50 explicit answers in 54 distinct handoff questions. Readers reproduced each of the 50 answers three times. On 147 of those 150 readings, they cited a location the coder had listed. On the remaining three, readers chose a relevant alternate step, D04 junior-style S8, about the drive deposited at the kiosk. All 18 records stayed in the denominator, including the blocked submission.
- **Filling gaps.** Readers supplied “unknown” in all 12 readings of the four unstated answers. Those choices matched the evidence key. They received no credit for matching the original record. No reader reported silence in those four situations.
- **Checking the evidence.** All 162 answers already matched the key before exhibits. All still matched after verification and cited a predeclared sufficient set. No verdict changed. All six packets have one yes, one no and one unknown. That pattern may have made the third answer predictable. The citation check verifies IDs and coverage. It cannot prove how carefully somebody read.
- **Resuming work.** All 54 readings named a valid unresolved step and a reopening condition. Whole-record reviewers judged all 54 selected conditions useful. A single chosen gap need not be the highest priority or cover all outstanding work. There were 62 unresolved visits across the original investigations.
- **Effort.** The AI median ease rating was 4/5 on both tasks. Four first readings were rated 3/5. Reviewers mentioned similar drive identifiers, equating something appearing on screen with a person seeing it, and uncertainty about which person read the remaining rows. The median record had 13 steps, 18.5 findings and 69 exhibit citations, counting repeats. Only actual human sessions can establish elapsed effort, training needs and assistance required.

## What a short summary lost

As a separate exploratory check, three fresh readers each received six records without the questions or exhibits. They wrote summaries of 133 to 148 words for the next shift. A separate coder for each case checked the summaries against the same questions. This tests selection and compression as well as reconstruction. The short summaries and the prompted readings have different tasks, readers and denominators.

| Case | Complete original records | Prompted matches | Explicit answers retained in short summaries | Summaries matching the evidence on all three |
| --- | ---: | ---: | ---: | ---: |
| D01 Message delivery | 3/3 | 27/27 | 9/9 | 3/3 |
| D02 Publishing change | 2/3 | 24/27 | 7/8 | 2/3 |
| D03 File transfer | 0/3 | 18/27 | 5/6 | 0/3 |
| D04 Missing drive | 3/3 | 27/27 | 6/9 | 0/3 |
| D05 Regional outage | 3/3 | 27/27 | 8/9 | 2/3 |
| D06 Access review | 3/3 | 27/27 | 9/9 | 3/3 |
| Combined | 14/18 | 150/162 | 44/50 | 10/18 |

The summaries retained 35/36 explicit yes or no answers and 9/14 explicit unknowns. One summary supplied an unknown for an unstated question, bringing total agreement with the evidence to 45/54. Nine questions went unmentioned at the required precision. None of the summary answers contradicted the evidence key.

The following details explain why a reader could reach the right result and still lose the investigative thread.

- **File transfer, D03.** A clerk recalled reading four rows. Records of later activity were missing. All three handoffs discussed the other 236 rows in general. None explicitly resolved whether that same clerk personally read a fifth distinct row by 10:00 UTC. For an unresolved finding, preserve the named person, object, threshold and time window. Keep an unknown about viewing separate from authorization. The autonomous handoff’s F8 asked whether another approval existed. It cited three exhibits and zero steps. The checker properly blocked finalization. The submitted map remains untouched.
- **Publishing change, D02.** A table entering a viewport on either page load is different from a person noticing the changed hours. The autonomous handoff left the exact visibility question implicit. Keep the two events separate.
- **Missing drive, D04.** All three short summaries left the operator uncertain in general. The reference coder wanted the conclusion about Wren specifically. This is a judgment about the precision of a summary. Record both the person under consideration and the scope of the uncertainty when it matters.

**Recommendation for the human trial.** First run the frozen baseline. Then compare a handoff view that preserves each unresolved question verbatim, the person or object, relevant time, supporting step and exhibit, and exactly what would reopen it. Distinguish an unanswered question from a recorded unknown. Ask whether the receiver can continue without the sender. The evidence here does not justify changing Core routes.

## What was checked

The retained 4.0.0-draft.8.1 Core SHA-256 is `6c45301d40c8e19998b8bb4a45b6012e9aa5f17fed4ad63b48dcd328c7ebc89b`. The 206 research files in v6, v7, v8 and v8r1 were compared byte for byte with the retained draft8-retest archive. Its SHA-256 is `ead12d485edbf4d72da5bb6a40e97501cc28dfc96807fcc109007e5527e6e974`. The study lives in a separate sibling directory. The freeze is an archived snapshot with a manifest. No Git tag or public release was created.

The frozen compact checker accepted 205/205 visits, comprising 82 entries and 123 transitions, plus 102 supporting dependencies and 73 inventory rows. Fourteen visits returned to a question already on the same path. The sample exercised 29 of 527 distinct questions and 36 of 890 distinct transitions. Some entries started separate lines of inquiry. This establishes recorded path validity only for this sample. It does not establish coverage of every possible route.

In a supplemental review eight fresh reviewers assessed 18 originals and six altered copies in mixed groups. Each original finding received one assessment. Of 335 findings, 334 had a defensible conclusion and cited path. Only D03 autonomous F8 lacked its path. The review panel identified all six reversed findings in the copies without target hints.

A separate targeted check used two complementary panels. Two reviewers per panel checked a specified finding on each case. They rejected 12/12 reversed readings and accepted 12/12 unchanged readings. These are six deliberately reversed yes or no results, each seen twice in each condition. All six changes invalidated the old digest. All six copies passed structural checks with a newly computed digest. A digest checks bytes against a trusted baseline. It cannot establish factual accuracy or signer identity.

## Study limits and provenance

The original design and evidence key are in the inputs directory. The original authors had no answer key or probe list. Readers saw anonymous records and three questions. Initial readings were archived and hashed before source release. Separate coders read the same records without exhibits. Separation relied on scoped instructions and staged files on a shared machine. Independent contexts can still share model bias. One reference coding per handoff makes some boundary decisions sensitive to interpretation. The offline report exposes alternate anchors and source wording.

The initial investigator instruction inherited a line requesting twelve objects. Its opening instruction and each assigned packet specified three incidents. All investigators submitted exactly one record per assigned incident. The archived wording is preserved. For a new study, correct that line in a separately versioned protocol. Vary the mix of yes, no and unknown outcomes and include deliberately absent conclusions. The unmarked whole-record checks and short summaries are exploratory additions. No original score was changed in response to them.

## Read and reproduce

Open ORCIRA-transfer.html in the expanded study package. Select a source and a reader. Follow any F for a finding, S for a step or E for an exhibit. The Core trace shows parents, additional dependencies, returns and findings. The shift summary belongs to the selected author’s record, independent of the prompted reader selector.

The package includes original submissions in framework/handoff81/observations, anonymous returned readings and coding in results, and 17 individually checked exports in records. The blocked original is in observations/A1.json. See handoffs.csv for per-record results, routes.csv for individual visits, checks.csv for all 162 decisions, readings.csv for friction and reopening text, finding-review.csv for whole-record checks and shift-summaries.csv for the separate retention test. Control results are excluded from the primary scores.

Run from framework/handoff81 with Python 3.10 or newer and Node 24. Use a new absolute output directory. The rebuild needs no network. It checks hashes, recreates blinded assignments, replays the frozen checker and recomputes scores from recorded judgments. New model responses would be a separate run.

```sh
sh reproduce.sh /tmp/orcira-transfer-rebuilt
```

For real sessions, read human/START.md before distributing any files. The standalone human kit contains no scoring key. For the mixed study, place the 12 reviewed author exports in a private directory under their assigned filenames J1.json through J6.json and S1.json through S6.json. The builder requires the version, case, digest and readiness check to pass. If a record fails, preserve it and report the incomplete cohort. Never silently replace a human record with an AI one. Use only one reading mode per participant.

```sh
python3 -B workshop.py /private/path/mixed /private/path/author-returns
python3 -B human_results.py /private/path/mixed /private/path/reader-returns /private/path/new-scores
```

For the enclosed AI-source pilot, pass the original human folder as the first argument to human_results.py. The scorer accepts completed reviewer JSON only and rejects duplicate participants, unknown assignments, missing stages, invalid references and early exhibit access recorded in the export. Keep raw notes private. The mixed study requires independent coding of the human senders. Their fidelity fields remain pending until a separate review. A participant’s recorded active time, navigation counts, assistance and ability to name reopening evidence warrant separate review.
