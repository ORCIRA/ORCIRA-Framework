from pathlib import Path
import json,sys

def verify(folder):
    def get(k):return json.loads((folder/(k+'.json')).read_bytes())
    def check(x):
        if not x: raise ValueError('supplemental audit mismatch')
    g,i,f,r,c=[get(k) for k in ['omissions','intake','counts','recount','carry']]
    v=g['agreement']
    check(g['cases']==v['both']+v['one']+v['no_flags']==i['stats']['proposals'])
    check(v['both']==i['stats']['both_gap'] and v['one']+v['both']==i['reasons']['omitted_issue'])
    check(v['same_question']<=v['both'] and v['same_question']>=v['same_category_and_question']==sum(g['common'].values()))
    check(sum(g['by_vote'].values())==g['votes']==v['one']+2*v['both'])
    for k in ['verdict','opportunities','backed']:check(i['stats'][k]==r[k])
    for k in ['free','recognition']:check(f['frames']['author'][k]==r[k])
    check(c['provisional']==i['status']['provisional'] and c['final_provisional']+i['status']['remaining']==500)
    check(c['post_ruling_shape_conflicts']==c['attempts']==0)
    profile=get('profile')
    counts=profile['provisional']
    check(counts['questions_by_state']==3*i['stats']['provisional_questions']>=counts['joined'])
    check(counts['changed']>=c['provisional'] and counts['renewed']>=c['provisional'])
    check(sum(profile['hold_multiplicity'].values())==i['status']['held'])
    check(sum(int(k)*n for k,n in profile['hold_multiplicity'].items())==sum(i['reasons'].values()))
    print('verified supplemental records',r['opportunities'],'opportunities',v['same_question'],'consistent gap references')

if __name__=='__main__': verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'data')
