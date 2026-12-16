# Browser qualification

Chrome 159.0.8154.59 ran offline files at 320, 390, 768 and 1280 CSS pixels with synthetic responses. The selected reading session was J1. The author desk used D01. No mock participant data is in the research scores.

The pilot test exercised the answer lock, unresolved step selection and reopening text, navigation, exhibit citations, checkpoints, export, explicit pause and the author review round trip. The imported D01 retained 14 steps, 17 findings, five review groups and the digest. The separate visibility test used a second browser tab to check automatic timing pause. See proof.json for measurements of the automated fixture. These times have no bearing on analyst performance.

The report test exercised each of 54 readings, including all 615 displayed step instances across three readers per record, the separate summaries, the missing step, finding and evidence navigation, responsive layout and absence of page errors. Scripts use the local macOS Chrome and Playwright installation. Run from an empty scratch folder to keep synthetic returns and screenshots separate. Set STUDY to the absolute path of the expanded full study directory.

```sh
node "$STUDY/framework/handoff81/qa/viewer-qa.mjs" "$STUDY"
BASE="$STUDY" node "$STUDY/framework/handoff81/qa/pilot-qa.mjs"
BASE="$STUDY" node "$STUDY/framework/handoff81/qa/actual-visibility.mjs"
```
