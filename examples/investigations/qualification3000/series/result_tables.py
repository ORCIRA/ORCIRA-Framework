"""Render or verify the matched tables using the shareable counts alone."""
import json,sys
from pathlib import Path
from collections import Counter
BASE=Path(__file__).resolve().parent
ARMS=('N','11','17','G11','G17')

def tables(end):
    folder=BASE/str(end)/'data'
    def read(name):return json.loads((folder/(name+'.json')).read_bytes())
    def line(*cells):return '| '+' | '.join(map(str,cells))+' |'
    def header(*cells):return [line(*cells),line('---',*['---:']*(len(cells)-1))]
    def bounds(x):return f'{x[0]:.2f} to {x[1]:.2f}'
    out=[f'# Matched results through case {end}', '',
         'The latest 25 are included in the stage totals. The first 100 historical events are separate. Each condition had the same cases. Guided conditions received the questions. Neutral planned twice without Core.','']
    for name,label in [('scores',f'{end-24}–{end}'),('pooled',f'101–{end}')]:
        panel=read(name)
        k='current' if name=='scores' else 'stage'
        out.extend(['## Cases '+label,'',*header('Measure','Neutral','Draft.11','Draft.17','Guided .11','Guided .17')])
        def metric(title,field,den=None,part='counts'):
            values=[]
            for a in ARMS:
                c=Counter(panel['arms'][a][part])
                values.append(str(c[field]) if not den else f'{c[field]}/{c[den]}')
            out.append(line(title,*values))
        metric('Alert plan','opening','opening_due')
        metric('Second plan','second','opening_due')
        metric('Correct','correct','due')
        metric('Supported','supported','due')
        metric('Initial support','supported','due','initial')
        metric('Revision support','supported','due','updates')
        metric('Required unknowns supported','supported_u','due_u')
        metric('Omitted answers','missing')
        metric('All answers supported per snapshot','fully_supported_snapshots','snapshots')
        metric('All answers supported per case','complete_supported','cases')
        metric('Verified findings','reconstructed','reviewed_findings')
        metric('Fully reconstructed cases','complete_reconstruction','cases')
        metric('Dependencies revisited','reassessed','dependencies')
        metric('Unsupported definite claims','unsupported')
        metric('Silent scope shifts','scope_shifts')
        metric('Stale proof','stale')
        metric('Content checks passed per case','all_checks','cases')
        metric('Assessments including resubmissions','work_total')
        out+=['','### Where draft.17 and neutral differed','',*header('Supported answers','Both','Only .17','Only neutral','Neither')]
        pairs=read('paired-answers')[k]['N']
        for title,key in [('Initial','initial'),('Revisions','updates'),('Total','support'),('Of these, required unknowns','unknown')]:
            out.append(line(title,*[pairs.get(key,{}).get(t,0)for t in ('both','candidate','other','neither')]))
        out+=['','### Assessment counts','',
            'A finding is counted as reused if at least one other finding cites that version as supporting evidence. A separate conclusion can be valuable without a later citation. Matched rows have the same set of supported requirements, including any shared omissions.','',
            *header('Comparison','Cases','Initial','Reused initial','Revision','Unchanged verdict','Resubmitted','Total')]
        for a,title in [('N','Neutral'),('G17','Guided .17')]:
            for key in ('all','identical'):
                for tag,arm in [('Draft.17', '17'),(title,a)]:
                    if a=='G17' and key=='all' and arm=='17':continue
                    t=Counter(read('reuse')[k][a][key][arm])
                    row=tag+' (all)' if key=='all' else tag+' (matched with '+(title if arm=='17' else 'draft.17')+')'
                    out.append(line(row,*[t[x] for x in ('cases','initial','initial_used','revision','stable','resubmission','total')]))
        out+=['','### Paired differences and uncertainty','',
              'Approximate 95% intervals from 5,000 paired resamples. Discovery and support use percentage points. Work uses the ratio of draft.17 to the comparison. Each group contains five investigations.','',
              *header('Draft.17 comparison','Estimate','By case','By group')]
        for a,title in [('N','neutral'),('11','draft.11')]:
            for key,what in [('second','Discovery'),('supported','Support')]:
                r=panel['contrasts']['17-'+a][key]
                out.append(line(what+' vs '+title,r['points'],bounds(r['case']),bounds(r['session'])))
        for a,title in [('N','neutral'),('G17','guided .17')]:
            d=read('work-intervals')[k][a]
            out.append(line('Work vs '+title,str(d['case']['ratio'][0])+'×',bounds(d['case']['ratio'][1:]),bounds(d['group']['ratio'][1:])))
        out.append('')
    out+=['## Latest cases by group','',*header('Cases','.17 discovery','.17 support','.11 support','Neutral support','.17 fully supported cases','.17 / guided work')]
    for i,(_,v) in enumerate(sorted(read('scores')['groups'].items())):
        n=end-24+i*5
        c=Counter(v['17'])
        out.append(line(f'{n}–{n+4}',str(c['second'])+'/'+str(c['opening_due']),
                        *[str(v[a].get('supported',0))+'/'+str(v[a]['due']) for a in ('17','11','N')],
                        str(c['complete_supported'])+'/5',str(c['work_total'])+'/'+str(v['G17']['work_total'])))
    return '\n'.join(out+['','[Decisions](RESULTS.md) · [Case counts](data/per-case.json) · [Methods](../README.md)',''])

if __name__=='__main__':
    n=int(sys.argv[1]);target=BASE/str(n)/'TABLES.md';content=tables(n)
    if not target.exists() and sys.argv[2:]==['--create']:
        with target.open('x') as out:out.write(content)
    assert target.read_text()==content
    print('Tables match the recorded counts')
