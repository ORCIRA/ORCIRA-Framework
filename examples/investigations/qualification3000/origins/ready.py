"""Submission status only. Confirm all respective contexts are terminal before advancing."""
from intake12 import *
from paired import ratings
from scope_check import proposals
from challenge import challenges
from stage9 import supplements,combine,drafts
from later import additions
from matching import matches
from inspect_issue import load as triggers
from judge import inspect

def coverage(root):
    for letters,n,item,verify in [
       (LETTERS,0,'alerts.txt',batch.parse_alerts),('F',2,'decisions.txt',lambda d:validate(d/'decisions.txt',read(d/'evidence.json'))),
       *[(c,5,'plans.txt',batch.plans) for c in 'PQW'],('S',5,'scope.txt',proposals),('T',5,'challenge.txt',challenges),
       (LETTERS,0,'skipped.txt',drafts),('L',5,'supplement.txt',supplements),(LETTERS,0,'keys.txt',combine),
       ('W',5,'additions.txt',additions),('I',2,'decisions.txt',lambda d:validate(d/'decisions.txt',read(d/'evidence.json'))),
       ('X',2,'pairs.out',ratings),('B',2,'pairs.out',ratings),('YZ',5,'review.txt',batch.review_receipt),
       ('UV',2,'trigger.txt',triggers),('MN',3,'match.txt',matches),('JK',3,'rulings.txt',inspect)]:
        done=partial=missing=0
        for lane in [c+str(j+1) for c in letters for j in range(n)] if n else list(letters):
            d=root/lane
            if not d.exists():continue
            if not (d/item).exists():missing+=1;continue
            try:verify(d)
            except (FileNotFoundError,ValueError,AssertionError,TypeError,IndexError,KeyError):partial+=1
            else:done+=1
        if done+partial+missing:print(letters,item,done,partial,missing)
if __name__=='__main__':coverage(Path(sys.argv[1]))
