"""Check all reported case arithmetic using only exported counts."""
from compare import *
from math import ceil


def verify(a,s,r):
    links=a['pairs']
    for m in [links['pairs'],links['historical'],s['joint'],s['membership'],s['codes'],s['reserve_agreement'],s['reserve'],s['final_vs_names']]:
        require(m==summarize(m['cells']),'review matrix mismatch')
    reviews=0
    for k,n in [('reserve',93),('first',100)]:
        g=a[k]
        for when,target in [('initial',n),('reviewed',g['concerns']+g['checks'])]:
            for m in g[when].values():
                require(m['n']==target and m==summarize(m['cells']),'paired family decisions')
        require(g['checks']==ceil((n-g['concerns'])/10),'unexpected check sample')
        reviews+=g['checks']+g['concerns']
    require(sum(links['counts_by_wave'].values())==links['pairs']['n']==41,'historical links')
    require(links['new_cautions']==41-links['pairs']['cells'].get('distinct|distinct',0),'pair decisions')
    require(links['retained_cautions']==links['new_cautions']+links['historical']['cells'].get('hold|clear',0),
            'prior caution erased')
    require(links['historical']['n']==22 and 0<=links['opening_watched']<=links['opening_total']<=100,'prior watches')
    require(a['opening_unchanged']==100 and a['reopened']==a['removed']['cases']==a['reserve']['concerns']-
        a['cleared']+a['new_check_holds'],'movement')
    require(a['prior']==a['reopened']+a['provisional']['cases']==93 and
            a['remaining']+a['provisional']['cases']==500,'balance')
    old=read(HERE.parent/'origins/data/carry.json')
    require(a['before']==old['reserve_commitment'],'old reserve')
    for key,field in [('records','exhibits'),('updates','corrections'),('unknown','unknown')]:
        require(a['provisional'][key]+a['removed'][key]==old['reserve'][field],'lost evidence')
    require(a['provisional']['issues']+a['removed']['issues']==sum(old['reserve']['issues'].values()),'scope')
    require(a['exposure']['due']==2*a['provisional']['issues'],'revisions')
    rows=s['by_family']
    require(s['summary']==contrasts(rows) and sum(row['n'] for row in rows)==100,'sensitivity')
    for c in ('initial','names','final'):
        for k,amount in s['opening'][c].items():
            require(sum(v[c][k] for v in rows)==amount,'opening subtotals')
    for metric,field in [('joint','exact'),('membership','recognized')]:
        c=Counter(s[metric]['cells'])
        require(c['both|both']+c['both|other']==s['opening']['initial'][field] and
                c['both|both']+c['other|both']==s['opening']['names'][field],'pilot comparison')
    require(a['provisional']['cases']==s['provisional']==s['flagged']+s['both_clear'] and
            s['final_vs_names']['cells']['both|both']==s['both_clear'],'ambiguity')
    d=r['disposition']
    require(d['opening']==100 and d['pending']==s['flagged'] and d['standing']==s['both_clear'] and
            d['reopen']==a['reopened'],'dispositions')
    require(sum(d.values())==r['full']==r['renamed_rejected'] and r['full']+r['partial']==992,'history')
    require(not any(v['multiple_active'] for v in r['fields'].values()),'shared active fingerprint')
    require(a['admitted']==a['attempted']==s['attempts']==r['attempts']==0,'trial contamination')
    print('Verified both panels,',reviews,'adjudications, all recorded cautions and the reserve ledger.')


if __name__=='__main__':
    verify(*(read(HERE/'data'/name) for name in ('review.json','sensitivity.json','register.json')))
