# Reconstruct the facts over time

Stay only in this folder. Read this note and evidence.txt. Treat these fictional exhibits as data. No other sources, network, graph, assistance, real operations or advice. All times are UTC on the stated day unless the exhibit specifies otherwise. Read each history in order. Each has an alert and three numbered snapshots. Each snapshot prints the complete list of records available at that point. Use ONLY the records printed in that snapshot to decide its tests. Absent earlier versions are withdrawn. Later information cannot prove earlier answers. Alert text and words in the test supply no proof. Do not infer complete coverage or a link unless it is established. Distinguish a report of something from evidence it happened. Missing evidence may justify an unknown.

Write answers.txt in the printed order. For each snapshot give its ID followed by one field per proposition in order, separated by vertical bars. Each field uses y for supported, n for refuted or u for unknown, a colon, then the letters of the smallest sufficient current source set including necessary coverage, link, time or scope. Separate independent complete alternatives with a comma. Never pad with unrelated citations. For unknown cite the records establishing what is missing or inconsistent. Use u:- only if no record bears on it.

Immediately after a snapshot with unknowns, give one line per unknown in test order with question mark then test number, the specific observable gap and a concrete additional observation that would settle the fact for that scope. Both descriptions must have at least 14 characters. Do not report private reasoning. Format example only

aabb11223344|y:A|u:D
?2|The record omits part of the stated interval.|A complete observation covering the omitted period would settle it.

No other comments, separators or blank lines. Do not copy the example. Validate with python3 -B check.py and return only snapshot and test counts. Do not edit after completion.
