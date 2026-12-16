"""Verify a redacted public checkpoint. No access to any reserved questions or answers."""
import csv,json,sys
from hashlib import sha256
from pathlib import Path
from aggregation import evaluate,need

def targets(folder):
    stats=evaluate(folder)
    get=lambda name:json.loads((folder/name).read_bytes())
    need(stats==get('sensitivity.json'),'sensitivity changed')
    x=get('review.json')['key']
    y=get('selection.json')
    q=y['selected']
    r=get('custody.json')
    need(r['contexts']==sum(r[k] for k in ('authors','reference_readers','event_reviewers','key_adjudicators','event_adjudicators')),'roles')
    disagree=x['objectives']-x['opening_agree']
    both=(x['author_open']+x['reader_open']-disagree)//2
    opening=dict(both=both,author_only=x['author_open']-both,reader_only=x['reader_open']-both,
                 neither=x['opening_agree']-both)
    need(sum(opening.values())==x['objectives'] and min(opening.values())>=0,'invalid opening counts')
    # Integer ceiling avoids rounding down a partial required success.
    return dict(scope='Pooled success floors if all reserved opportunities remain due. No investigator has attempted these cases.',
        pre_resolution_opening=opening,discoverable=q['discoverable'],minimum_found=(9*q['discoverable']+9)//10,
        due=q['opportunities'],minimum_direct_correct=(95*q['opportunities']+99)//100,
        minimum_direct_correct_supported=(95*q['opportunities']+99)//100,
        independent_reconstruction_fraction=1,required_reassessments_fraction=1,unsupported_determinate_allowed=0,
        stale_allowed=0,silent_scope_shifts_allowed=0,max_work_ratio_if_quality_met=1.25,
        analyst_performance=None,neutral_comparison=None,qualified=0)

if __name__=='__main__':
    d=Path(sys.argv[1])
    data=targets(d)
    if len(sys.argv)==3 and sys.argv[2]=='save':
        with (d/'targets.json').open('x') as f:
            json.dump(data,f,indent=2)
            f.write('\n')
    else:
        need(json.loads((d/'targets.json').read_bytes())==data,'target drift')
    print('Redacted arithmetic and target calculations agree.')
