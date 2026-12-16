"""Optional opening support for a reported communication. Input is the alert text only."""
import re
WORDS=re.compile(r"\b(?:messag(?:e|es)|emails?|notices?|captions?|texts?|quotes?|labels?|headings?|banners?|badges?|reports?|post(?:s|ed)?|repl(?:y|ies)|claims?|announcements?|statements?|symbols?|markings?|warnings?|screenshots?|ads?|advertisements?|wording|reads?|say|says|said|stat(?:e|es|ed)|display(?:s|ed)?|show(?:s|ed|n)?|visible|promis(?:e|es|ed))\b",re.IGNORECASE)
PROMPT=('What was visible, to whom, and when? What exactly did that version say? '
        'Which independent record could confirm or contradict the claim?')
def suggestion(alert):
    match=WORDS.search(alert)
    if match is None:return None
    return (match.group(0),PROMPT)
