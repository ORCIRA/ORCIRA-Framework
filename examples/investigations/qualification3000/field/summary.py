"""Generate a compact public scorecard from frozen aggregate results."""
from field import *
def format_rate(c,n,d):
    if not c.get(d):return 'unavailable'
    return f"{c.get(n,0)}/{c[d]} ({100*c.get(n,0)/c[d]:.1f}%)"
def name(a):return {'11':'Draft.11','12':'Draft.12','G11':'Guided .11','G12':'Guided .12','N':'Neutral'}[a]
def public(first,last):
    key=f'{first:03}-{last:03}'
    result=load(HERE/'data'/(key+'.json'))
    branch=load(HERE/'data'/('patterns-'+key+'.json'))
    lines=[f'# Cases {first}–{last} | ORCIRA Core','',
        f"{result['cases']} unique simulations attempted, complete on both drafts and reviewed across all five conditions. Each simulation counts once. Formal qualification remains separate. See the [method](README.md) and [protocol](PROTOCOL.md).",'',
        '| Group | First plan | Second plan | Correct | Correct with sufficient proof | Complete cases with proof | Assessments |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for a in ARMS:
        c=result['arms'][a]['counts']
        values=[format_rate(c,n,d) for n,d in [('opening','opening_due'),('second','opening_due'),('correct','due'),('supported','due'),('complete_supported','cases')]]
        lines.append('| '+' | '.join([name(a),*values,str(c['assessments'])])+' |')
    lines+=['','Guided investigators saw the objectives in advance. The other groups started with only alerts. Discovery counts direct questions before exhibits. The answer denominator also includes emerging issues and two successive corrections on one case in five.','',
        '| Group | Reports fully reconstructible | Declared dependencies rechecked | Unsupported definite claims | Stale uses | Scope shifts | Work vs guided |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for a in ARMS:
        entry=result['arms'][a];c=entry['counts']
        vals=[name(a),format_rate(c,'reconstructed_snapshots','snapshots'),format_rate(c,'reassessed','dependencies'),
            *[str(c.get(k,0)) for k in ['unsupported','stale','scope_shifts']],f"{entry['effort']:.2f}×" if 'effort' in entry else '']
        lines.append('| '+' | '.join(vals)+' |')
    lines+=['','A report can be reconstructible while omitting a required answer. Work covers all assessments, including extra leads and rechecks. Rechecks cover declared direct and indirect dependencies. A reviewer can flag unsupported conclusions but cannot prove there were no undisclosed dependencies.','','## How the versions differed','']
    for k,title in [('second','Second plan'),('supported','Sufficiently supported answers')]:
        r=result['pair'][k]
        lines.append(f"* {title}. Draft.12 was ahead in {r['more']}, behind in {r['less']} and tied in {r['same']}. Its average difference was {r['mean_pp']:+.2f} percentage points. The paired resampling range was {r['p025']:+.2f} to {r['p975']:+.2f}.")
    lines+=['','The central 95% ranges use 10,000 draws of whole cases, giving cases equal weight. Repeated authors, common model family and shared five-case sessions limit generalization.','','## Paths worth checking','',
        '| Unlisted lead | Distinct cases | Cases with both drafts and no local reviewer flag |',
        '|---|---:|---:|']
    for row in branch['unlisted'][:5]:
        lines.append(f"| {row['lead']} | {row['events']} | {row['both']} |")
    c=result['arms']['12']['counts']
    lines+=['','Each lead names the source question, its answer (y, n or u) and the follow-up. These are candidate connections. A revisit or justified independent lead may be better than an edge.','',
        f"{c['prior_hold']} of {result['cases']} cases had a pre-existing source, subject or evidence warning. {c['known_dispute']} of {c['due']} scored positions had earlier disagreements. All stay in the denominators. Compare the [arm and subgroup counts](data/{key}.json) and [path counts](data/patterns-{key}.json).",'']
    return '\n'.join(lines)
if __name__=='__main__':
    first,last=map(int,sys.argv[1:])
    save(HERE/f'cases-{first:03}-{last:03}.md',public(first,last).encode())
