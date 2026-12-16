"""Secondary decomposition by budget, first choices and follow-up, plus failures."""
from stage import *
def ceilings(rows):
    profile={};required=Counter()
    for p in rows.values():
        need_all=len(p['claims'])
        required[next(n for n in range(1,len(p['sources'])+1) if chance(p,n)[1]==need_all)]+=1
    for budget in range(1,max(len(p['sources']) for p in rows.values())+1):
        best=all_possible=0
        baseline=Fraction()
        for p in rows.values():
            expected,maximum=chance(p,min(budget,len(p['sources'])))
            best+=maximum;baseline+=expected;all_possible+=maximum==len(p['claims'])
        profile[str(budget)]=dict(uniform=round(float(baseline),3),best=best,complete=all_possible)
    return dict(budget=profile,min_sources=required)
def decompose(p,first,picked):
    total=len(p['claims']);actual=access(p['claims'],picked)
    _,best=chance(p,3)
    after=max(access(p['claims'],first|{t}) for t in set(p['sources'])-first)
    need(total>=best>=after>=actual,'bounds')
    return Counter(no_room=total-best,first_pair=best-after,followup=after-actual,selected=actual,
                   reached_max=actual==best,used_three=len(picked)==3)
def review(root):
    rows=verify(root)
    saved=load(HERE/'data/126-150.json')
    score=load(root/'scores/126-150.json')
    need(pin(score)==saved['receipt'],'score drift')
    readings=score['scores'];category=defaultdict(Counter);timing=Counter()
    failures=[];counts=defaultdict(Counter);adjacent=defaultdict(set)
    for b in BLOCKS:
        picks=choices(root,rows,b)
        mapping,runs=project(root,rows,b)
        labels={mapping[k]:v for k,v in grade_check.parse(root/f'R{b}').items()}
        cues,_=reference.generate(root,b,'verify')
        for n,arms in runs.items():
            for j,q in enumerate(rows[n]['claims']):
                if q['opening']!='a':continue
                common=all(labels[n,a,0][1][j]=='0' for a in ['11','15','N'])
                if common:
                    timing[cues[n,j]]+=1
                    timing['supported_all']+=all(labels[n,a,0][2][j]==q['key'][0]['answer'].upper() for a in ['11','15','N'])
                for a in ARMS:
                    if labels[n,a,0][1][j]=='0':
                        failures.append((n,a,0,'missed_plan',j))
            for a,(plans,states) in arms.items():
                first,selected=picks[n,a]
                category[a].update(decompose(rows[n],first,selected))
                for i,state in enumerate(states):
                    x,y,z,firm,scope,mis,fail,_=labels[n,a,i]
                    for j,q in enumerate(rows[n]['claims']):
                        if z[j]!=q['key'][i]['answer'].upper():
                            kind='omitted' if z[j]=='-' else 'unsupported_answer' if z[j].lower()==q['key'][i]['answer'] else 'incorrect'
                            failures.append((n,a,i,kind,j))
                    for kind,ids in [('unsupported_definite',firm),('drift',scope),('mismatch',mis),('unverified',fail)]:
                        failures.extend((n,a,i,kind,k) for k in ids)
                    if i:
                        affected=f.closure(states[i-1],rows[n]['updates'][i-1]['withdraws'])
                        failures.extend((n,a,i,'missed_recheck',k) for k in affected if state[k]['phase']!=i)
                    stale=set()
                    for k,r in sorted(state.items()):
                        if not set(r['refs'])<=set(active(rows[n],i)) or stale.intersection(r['uses']) or (i and k in affected and r['phase']!=i):
                            stale.add(k);failures.append((n,a,i,'stale',k))
                        if r['phase']!=i:continue
                        if a in ('11','15') and r['q'] not in ('GAP','-') and k not in set(firm+scope+mis+fail):
                            adjacent[r['q']].add(rows[n]['code'][0])
                    if i==0:
                        for j,q in enumerate(rows[n]['claims']):
                            if q['opening']=='a':
                                category[a]['planned']+=int(y[j])
                                category[a]['planned_without_sources']+=int(y[j]=='1' and not supported(q,selected))
                                category[a]['unplanned_with_sources']+=int(y[j]=='0' and supported(q,selected))
    for n,a,i,kind,k in failures:counts[a][kind]+=1
    for a in ARMS:
        arm=saved['arms'][a];c=Counter(arm['counts']);t=counts[a]
        need(t['missed_plan']==c['opening_due']-c['second'] and t['omitted']+t['incorrect']+t['unsupported_answer']==c['due']-c['supported'],'objective failures')
        for key,canonical in [('drift','scope_shifts'),('unsupported_definite','unsupported'),('unverified','reviewed_findings'),('stale','stale'),('missed_recheck','missed_rechecks')]:
            need(t[key]==c[canonical]-(c['reconstructed'] if key=='unverified' else 0),'integrity failures')
        need(category[a]['selected']==arm['selection']['selected'],'access coverage')
    data=dict(**ceilings(rows),loss=category,unmet=counts,missed_by_all=timing,unflagged_tests=len(adjacent),
              shared_across_subjects=sum(len(v)>1 for v in adjacent.values()),statement_subjects=len(adjacent['statement']),receipt=pin(failures))
    save(root/'failures.json',failures)
    save(HERE/'data/diagnostic.json',data)
    return data
if __name__=='__main__':
    os.umask(0o077)
    data=review(Path(sys.argv[1]))
    print('cross-check complete',data['missed_by_all'],data['min_sources'])
