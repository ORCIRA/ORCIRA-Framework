"""Invoke the pinned preparation process against this cohort."""
from screen17 import *
import review15 as previous
import update15 as original
old=previous.old

reading=reuse(old.reading,authored=selected)
collect_readers=reuse(old.ref.collect,reading=reading)
prepare=reuse(old.ref.prepare,collect=collect_readers,authored=selected)
resolve=reuse(old.ref.resolve,prepare=prepare)
refs=SimpleNamespace(resolve=resolve)
first=reuse(old.d.opening,authored=selected)
follow=reuse(old.d.more,opening=first)
mapping=reuse(old.d.mapping,more=follow)
discovery=SimpleNamespace(mapping=mapping,asked=old.d.asked)
start=reuse(old.start,ref=refs)
boundary=reuse(old.review,start=start)
count_questions=reuse(previous.count_questions,discovery=discovery,selected=selected)
conditions=reuse(previous.conditions,boundary=boundary)
reference_counts=reuse(original.reference_counts,mapping=mapping)
if __name__=='__main__':
    os.umask(0o077)
    root=Path(sys.argv[2])
    mode=sys.argv[1]
    if mode=='read':
        print('review rooms',{k:len(v) for k,v in reading(root,True).items()})
        print('planners',len(first(root,True)))
    elif mode=='follow':print('plans',len(follow(root,True)[1]))
    elif mode=='map':print('map',len(mapping(root,True)[1]))
    elif mode=='score':print('gap count',len(count_questions(root,True)[0]))
    elif mode=='judge':print('disputes',dict(prepare(root,True)[1]))
    elif mode=='resolve':print('resolution',resolve(root,True)[2])
    elif mode=='limit':print('matched controls',len(start(root,True)[1]))
    elif mode=='verify':print('conditions',len(boundary(root,True)[1]))
    elif mode=='done':print(conditions(root,True)[2])
    else:raise ValueError('mode')
