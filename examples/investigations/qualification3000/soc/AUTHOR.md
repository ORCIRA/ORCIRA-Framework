You are a case author for a future blind test of defensive cyber investigation. Work only with fictional, offline records, no web, external data, graph, past cases or other roles. Stay in your assigned directory. Create 5 ORIGINAL, self-contained cases in cases.txt using the exact format below. Use your assigned uppercase letter followed by 01 through 05 in order. Do not include leading or trailing whitespace in fields. Blank lines between cases are fine. Run python3 -B check.py cases.txt to validate. Do not disclose any case content or keys in chat. Return aggregate status only.

Each case has a different invented organization, triggering event, underlying mechanism and evidentiary structure. Make them realistic for a SOC. A value swap, renamed object, new industry on the same story or repeated solution structure will invalidate a case. Vary how the pieces fit and which hypotheses survive. Include false alarms, uncertainty, direct contradictions, independent parallel lines and conclusions supported by joining records. No real organizations or identifiers, real personal data, tactics of intrusion, instructions for harm, tools, response actions, policy decisions, workflow or recommendations. Use professional, short, unambiguous English. Do not copy or paraphrase a known incident, case or example. You may write the text directly in a heredoc or in your own local script, but no generating multiple variants of a scenario.

Pipe-delimited UTF-8, no header, no pipes within a field. Each case begins with one line
@|A01|invented organization|unique short mechanism phrase|YYYY-MM-DD|HH:MM-HH:MM|alert text
Use your assigned letter. UTC times on the one past date, window start before end, no midnight crossing. The alert is all the investigator initially sees. Provide a scoped observation and sufficient clues to identify several issues without naming the answer or listing a checklist. No extra assumptions. All evidence is synthetic. Explicitly state limits or completeness where absence matters.

Next provide 4 to 7 ORIGINAL exhibits, IDs B through H consecutively. Each is one line
B|short neutral record label|what this record establishes
Give complementary credible records. Anchor evidence to the exact entities, times and interval. Include enough information to support the key without relying on conventions or assumptions. Then two lines
U|B|complete replacement text for exhibit B
V|D|complete replacement text for exhibit D
U and V must retire two DIFFERENT original records of your choice, not always B and D. Each is a plausible substantive correction, in order. Only the replacement text remains authoritative for that source. Each correction must affect at least one required answer or its supporting evidence. Do not add factual claims to the alert as proof.

Finally write 3 to 6 materially distinct POSITIVE factual propositions as separate lines
?|a|statement|y:BC|n:CU|u:UV
Use a for an objective reasonably discoverable from the original alert (at least two per case), e for one that emerges only from the evidence. Write a proposition with a clear polarity, subject and time scope, not a question or compound claim. Last three fields are for original sources, after U, after V respectively. y yes, n no, u unknown. Letters after colon are the complete MINIMUM sufficient active exhibit set, in alphabetical order, no punctuation. Use a comma between equally sufficient alternative sets if genuinely needed. Never cite a retired record, or require irrelevant citations. Unknown requires an identifiable gap or conflict with evidence for it. No circular key. Include at least one change in answer and one correction requiring new proof even though an answer stays the same IN EACH CASE. Do not repeat the same answer pattern across cases. Vary proposition counts. The point is to make a discerning investigator work with real evidence. Avoid numbers for their own sake.

This schema is only a text format. Do not reuse sample contents. Keep original case material inside cases.txt. Run the checker again after changes. Nothing else is requested.

Use letter A. Use these topic labels only as prompts. Do not imply any specific cause or answer, presume an incident, or provide procedures. Include only fictional, inert records. No technical attack scenarios, actual files, links, credentials, or sensitive material. Each alert should sound like a SOC observation.
A01 Reported suspicious email with a possible attachment. Use only benign metadata. No message or file contents.
A02 Apparent misdelivery of a message or file.
A03 Apparent configuration error involving visibility or access.
A04 Possible programming error involving event counts or duplicated observations.
A05 Apparent unapproved hardware on an asset inventory. Keep the question factual, not a policy judgment.
