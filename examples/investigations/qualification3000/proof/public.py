"""Verify aggregate accounting independently of protected reviewer folders."""
from panels import Counter, METHODS, HERE, pins, need, read, digest
from analysis import assess

def check_pair(g):
    need(set(g)==set('n consensus both neither ordinary_only structured_only ordinary structured delta'.split()),'pair shape')
    need(all(type(n)==int and (k=='delta' or n>=0) for k,n in g.items()),'count')
    need(g['both']+g['ordinary_only']+g['structured_only']+g['neither']==g['n'],'pair denominator')
    need(g['n']-g['neither']<=g['consensus']<=g['n'],'unmatched reference')
    for m in METHODS:need(g[m]==g['both']+g[m+'_only'],'method mismatch')
    need(g['delta']==g['structured']-g['ordinary'],'difference')

def validate(d,x):
    overall=d['total']
    check_pair(overall)
    need(d['missing']==0 and d['n']==overall['n']==98 and len(d['flow'])==4,'sample')
    need(sum(q['eligible'] for q in d['flow'])==98 and
         all(q['eligible']+q['excluded_identity']==q['held']<=q['total']==100 for q in d['flow']),'flow')
    need(len(d['blocks'])==d['unique_blocks']==36,'blocks')
    for rows in [d['blocks']]+[list(group.values()) for group in d['strata'].values()]:
        for row in rows:check_pair(row)
        need(all(sum(r[k] for r in rows)==value for k,value in overall.items()),'subgroup')
    need(assess(d['blocks'],d['strata'])==d['analysis'],'sign or sensitivity')
    for m in METHODS:
        info=d[m]
        c=info['total']
        need(c['primary']==overall[m]<=c['lead_agrees']<=overall['consensus'],'agreement')
        need(c['primary']<=c['recovered']<=d['n'],'proof')
        need(c['same_proof']<=c['same_verdict']<=d['n'],'verdict')
        need(sum(info['sizes'].values())==d['n'] and
            sum(int(k)*v for k,v in info['sizes'].items())==c['lead_sources'],'size')
        need(c['definite_unconfirmed']==sum(c[k] for k in ('definite_conflict','definite_reader_split','definite_not_reproduced')),'unconfirmed')
        need(sum(map(sum,(g.values() for g in info['removal'].values())))==overall[m],'initial removals')
        observed=Counter()
        for path,n in info['transitions'].items():
            full,y,proof,drop=path.split('/')
            need(full in ('y','n','u','split') and y in ('y','n','u') and len(proof)==len(drop)==2 and
                 set(proof+drop)<=set('ynu') and type(n)==int and n>0,'labels')
            observed.update(n=n,consensus=n*(full!='split'),primary=n*(y==full and proof==2*y),
                removed_unknown=n*drop.count('u'),lead_agrees=n*(y==full),recovered=n*(proof==2*y),
                determinate=n*(y!='u'))
        need(observed['n']==d['n'] and observed['consensus']==overall['consensus'],'response denominator')
        for k in ('primary','removed_unknown','lead_agrees','recovered','determinate'):need(observed[k]==c[k],k)
        groups=x['counts'][m]
        need(sum(groups['origins'].values())==c['lead_sources'],'removal coverage')
        tally=Counter()
        for tag,row in groups.items():
            if tag=='origins':continue
            need(all(type(n)==int and n>=0 for n in row.values()),'invalid removal count')
            need(row['all_unresolved']+row['any_same']<=row['proofs'] and row['ambiguous']<=row['proofs'],'proof counts')
            need(row['deletions']==sum(v for k,v in row.items() if k not in
                 ('all_unresolved','any_same','ambiguous','proofs','deletions')),'drop classes')
            if tag.endswith('_one'):need(row['proofs']==row['deletions'],'singleton')
            if tag.endswith('_multi'):need(2*row['proofs']<=row['deletions'],'multiple')
            tally.update(row)
        need(tally['proofs']==d['n'] and tally['deletions']==c['lead_sources'],'complete removals')
        need(sum(row['proofs'] for g,row in groups.items() if g.startswith('failed'))==d['n']-overall[m],'failed')
    z=x['common']
    need(z['all_both']+z['any_either']<=z['proofs']<=d['strata']['match']['identical']['both'],'common proofs')
    need(z['original_same_both']<=z['same_record']<=z['any_both']<=z['any_either'],'shared removals')
    need(x['fresh_views']==110 and z['deletions']>=2*z['proofs'],'supplement')

def verify():
    pins()
    validate(read(HERE/'data/results.json'),read(HERE/'data/removals.json'))
    print('Verified original and secondary counts, strata, sign test and paired resampling')

if __name__=='__main__':verify()
