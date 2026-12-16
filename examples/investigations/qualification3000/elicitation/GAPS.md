Supplementary audit of already flagged omissions. Do not edit the earlier ratings or add any new concerns. Write gaps.txt only. For each prior gap flag in ratings.txt in order, identify the single most important actual omitted fact already flagged and select its closest explicit question number from mapping.txt. If the other list also explicitly asks for the same fact, identify its index as well, otherwise 0. Use a single best question per list, no question spanning unrelated issues. If your original notation is ambiguous or you cannot tie it to any actual question, use 0 for both and U. Do not presume the reason must be recoverable. This is an audit, not a change of ruling.

Each line is ID|A index|B index|category. Use exactly one category for the material fact that was missing.
S scope of affected population, artifacts or extent
T time, duration or order
P provenance, origin, source legitimacy or authorization
C causal link, mechanism or dependency
E whether a specific action, transfer or other event actually happened
I resulting impact, exposure, loss, use or downstream effect
A alternative explanation, contrary evidence or proof limitations
O other distinct factual concern
U unclear, use both indices zero
If multiple labels fit, choose what the question is directly asking. No narrative. No other files, roles, network or technical activity. Run python3 -B gaps.py. Report counts only.
