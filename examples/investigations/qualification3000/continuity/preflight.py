"""Print aggregate readiness. No ballot content. Terminal role status is checked separately."""
from frozen import *
from collections import Counter
from stage9 import supplements,combine
from inspect_issue import load as triggers
from judge import inspect
from paired import ratings
from lineage_reader import validate
from delta_check import judge
from later import additions
from matching import matches

def preflight(d):
    stages=[(LETTERS,['records.txt','skipped.txt'],stage9.drafts),(['L'+str(i) for i in range(1,6)],['supplement.txt'],supplements),
        (LETTERS,['keys.txt'],combine),(['W'+str(i) for i in range(1,6)],['additions.txt'],additions),
        (['I1','I2'],['decisions.txt'],lambda p:validate(p/'decisions.txt',read(p/'evidence.json'))),
        (['X1','X2'],['pairs.out'],ratings)]
    for groups,n,files,validator in [('YZ',5,['opening.txt','locked','review.txt'],batch.review_receipt),
            ('UV',2,['trigger.txt'],triggers),('MN',3,['match.txt'],matches),
            ('JK',3,['opening.txt','locked','rulings.txt'],inspect)]:
        stages.append(([g+str(i) for g in groups for i in range(1,n+1)],files,validator))
    for lanes,files,test in stages:
        counts=Counter();lines=0
        for name in lanes:
            folder=d/name
            if not folder.exists():continue
            if (folder/files[-1]).exists():lines+=len((folder/files[-1]).read_text().splitlines())
            if not all((folder/n).is_file() for n in files):counts['missing']+=1;continue
            try:test(folder)
            except (ValueError,AssertionError,IndexError,KeyError,TypeError):counts['partial']+=1
            else:counts['complete']+=1
        if counts:print(files[-1],dict(counts),'lines',lines)
if __name__=='__main__':preflight(Path(sys.argv[1]))
