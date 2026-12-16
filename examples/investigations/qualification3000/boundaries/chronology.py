"""Check original local ordering as a supplementary control. Copies cannot verify chronology."""
from batch import *

def audit(folder,phase='all'):
    checks={}
    def verify(label,prior,after,count,kind=None):
        anchor=folder/prior
        paths=sorted(folder.glob(after))
        require(len(paths)==count,label+' assignment count')
        for path in paths:
            p=path.parent/kind if kind else anchor
            require(p.is_file() and path.is_file() and p.stat().st_mtime_ns<path.stat().st_mtime_ns,label+' ordering')
        checks[label]=count
    verify('plans after alert freeze','alert-lock.json','[PQW]?/plans.txt',15)
    verify('editing after nominations','plans-PQ.json','S?/scope.txt',5)
    verify('scope challenge after scope edit','scope-base.json','T?/challenge.txt',5)
    verify('exhibits after opening scope','scope-final.json','?/records.txt',10)
    verify('exhibits after independent plans','commit-WPQ.json','?/records.txt',10)
    if phase=='opening':return checks
    verify('completeness after evidence','drafts.json','L?/supplement.txt',5)
    if phase=='scope':return checks
    verify('keys after extended scope','scope-extended.json','?/keys.txt',10)
    if phase=='keys':return checks
    verify('second inquiries after keys','proposals.json','W?/additions.txt',5)
    verify('matches after second inquiries','new-plans.json','[MN]?/match.txt',6)
    verify('evidence after individual timing decision','','[YZ]?/review.txt',10,'locked')
    verify('adjudication after readers','readers.json','[JK]?/opening.txt',6)
    verify('rulings after individual timing decision','','[JK]?/rulings.txt',6,'locked')
    return checks

if __name__=='__main__':
    root=Path(sys.argv[2]);out=STUDY/'data/order.json'
    values=audit(root)
    lock(out,values,sys.argv[1]=='seal')
    print('ordered pairs',sum(values.values()))
