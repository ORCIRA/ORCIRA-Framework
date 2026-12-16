"""Fail-closed research bookkeeping. A digest checks identity, never source truth."""
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

STAGES={100:100,500:400,2500:2000,3000:500}
ARMS=('neutral','baseline','baseline_guided','candidate','candidate_guided')
DISPOSITIONS=('reported','timeout','failed')
CHECKS=('rights','event_review','evidence_review','blind_review','key_review')
SPLIT_KEYS=('organization','family','template','provider')
REQUIRED=('event','alert','key','exhibit_set','assignment','timing','graph','baseline_graph')
HEX=re.compile('[0-9a-f]{64}')


def valid(x):
    return isinstance(x,str) and HEX.fullmatch(x) is not None


def commit(data):
    return sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def verify_admission(item):
    if item.get('type') not in ('observed','constructed'):
        return 'ineligible source class'
    if type(item.get('stage')) is not int or item['stage'] not in STAGES:
        return 'invalid stage'
    if any(not valid(item.get(k)) for k in REQUIRED):
        return 'missing commitment'
    if item['graph']==item['baseline_graph']:
        return 'identical candidate and comparator'
    if item.get('previously_seen') is not False or item.get('resolved_identity') is not True:
        return 'unresolved independence'
    if any(not isinstance(item.get(k),list) or not item[k] or not all(map(valid,item[k])) for k in SPLIT_KEYS):
        return 'missing cluster commitments'
    if not isinstance(item.get('attestations'),dict) or set(item['attestations'])!=set(CHECKS):
        return 'missing review'
    for check in CHECKS:
        review=item['attestations'][check]
        if not isinstance(review,dict) or not valid(review.get('record')) or review.get('accepted') is not True:
            return 'incomplete '+check
    if not isinstance(item.get('participants'),dict):
        return 'missing role assignments'
    roles=item['participants']
    names=('author','grader','reconstructor',*ARMS)
    if set(roles)!=set(names) or not all(map(valid,roles.values())) or len(set(roles.values()))!=len(names):
        return 'overlapping assignments'
    return None


def audit(items,results,development=()):
    # All members of a conflict are withheld, independent of submission order.
    problems={}
    index={}
    groups={}
    for d in development:
        for field in SPLIT_KEYS:
            for value in d[field]:
                groups.setdefault((field,value),set()).add('development')
        for field in ('event','exhibit_set'):
            groups.setdefault((field,d[field]),set()).add('development')
    for row in items:
        key=commit(row)
        if key in index:
            raise ValueError('Duplicate registration')
        index[key]=row
        reason=verify_admission(row)
        if reason:
            problems[key]=reason
            continue
        for field in ('event','exhibit_set','assignment'):
            groups.setdefault((field,row[field]),set()).add(key)
        for field in SPLIT_KEYS:
            for value in row[field]:
                groups.setdefault((field,value),set()).add(key)
    for (field,_),keys in groups.items():
        active=keys-{'development'}
        if not active:
            continue
        stages={index[k]['stage'] for k in active}
        if 'development' in keys or len(stages)>1 or (field in ('event','exhibit_set','assignment') and len(active)>1):
            for k in active:
                problems[k]='overlap or replay'
    eligible=set(index)-set(problems)
    by_stage=Counter(index[k]['stage'] for k in eligible)
    if any(n>STAGES[s] for s,n in by_stage.items()):
        raise ValueError('Registration exceeds frozen stage quota')
    outcomes={}
    for result in results:
        key=result.get('registration')
        if key not in eligible:
            raise ValueError('Unregistered or conflicted attempt')
        if key in outcomes:
            raise ValueError('Duplicate attempt, preserve separately as regression')
        arms=result.get('arms',{})
        if not arms or not set(arms)<=set(ARMS):
            raise ValueError('Missing or invalid arm')
        if any(not valid(r.get('receipt')) or r.get('status') not in DISPOSITIONS for r in arms.values()):
            raise ValueError('Invalid arm receipt')
        if len(set(r['receipt'] for r in arms.values()))!=len(arms):
            raise ValueError('Duplicated arm receipts')
        outcomes[key]=arms
    completed=[key for key,arms in outcomes.items() if len(arms)==len(ARMS) and
               all(r['status']=='reported' for r in arms.values())]
    return dict(target=sum(STAGES.values()),registered=len(items),withheld=len(problems),
                reasons=dict(Counter(problems.values())),admitted=len(eligible),attempted=len(outcomes),
                all_reports_returned=len(completed),attempts_with_missing_or_failed_arms=len(outcomes)-len(completed),
                by_stage={s:{'increment':n,'admitted':by_stage[s],
                            'attempted':sum(index[k]['stage']==s for k in outcomes)} for s,n in STAGES.items()},
                attempted_by_origin=dict(Counter(index[k]['type'] for k in outcomes)),
                final_holdout_committed=by_stage[3000]==500)


if __name__=='__main__':
    import sys
    source=Path(__file__).resolve().parent/'data'
    manifest=json.loads((source/'ledger.json').read_text())
    out=audit(manifest['applications'],manifest['attempts'],manifest['development'])
    Path(sys.argv[1]).write_text(json.dumps(out,indent=2)+'\n')
