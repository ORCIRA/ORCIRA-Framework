"""Descriptive checks of correction opportunities with private support references."""
from panels import *
from custody import capture
def profile(root,first,prior):
    selected=read(root/'provisional.json')
    require(commit(selected)==read(BASE/'data/intake.json')['status']['keys_commitment'],'wrong reservation')
    _,_,_,pairs=frame(authored(root),first,prior)
    cols=['same_alert','same_record','same_org','same_shape','same_cause']
    counts=Counter(edited_retained=len(set(selected)&capture(root)),all_held=len(read(root/'held.json')))
    for p in selected.values():
        counts['with_unknown']+=any(x['answer']=='u' for q in p['claims'] for x in q['key'])
        for q in p['claims']:
            for answer in q['key']:
                counts['questions_by_state']+=1
                counts['joined']+=all(len(w)>1 for w in answer['sources'])
            for j,u in enumerate(p['updates']):
                x,y=q['key'][j:j+2]
                lost=all(u['withdraws'] in w for w in x['sources'])
                new=all(u['id'] in w for w in y['sources'])
                counts['changed']+=x['answer']!=y['answer']
                counts['renewed']+=x['answer']==y['answer'] and lost and new
    return dict(provisional=dict(counts),repetitions={k:sum(p[k] for p in pairs) for k in cols},
                hold_multiplicity=dict(Counter(str(len(v)) for v in read(root/'held.json').values())))

if __name__=='__main__':
    os.umask(0o077)
    obj=profile(*map(Path,sys.argv[2:5]))
    lock(Path(sys.argv[5])/'profile.json',obj,sys.argv[1]=='seal')
    print(obj)
