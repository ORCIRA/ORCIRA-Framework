"""Separate structural checks, frozen graph definitions, and intake credit."""
from batch import *

def check_graph():
    pins()
    paths=[BASE.parents[1]/v/'shared/core.definition.json' for v in ('v11','v12')]
    a,b=map(read,paths)
    def strip(q):
        return [{k:v for k,v in row.items() if k!='metadata'} for row in q['questions']]
    require(strip(a)==strip(b),'substantive question drift')
    for k in ['entryQuestionIds','transitions']:require(a[k]==b[k],'graph drift')
    data=read(BASE/'data/structure.json')
    require(digest(paths[1])==data['pin'],'candidate drift')
    require(data['contexts']==len(b['questions'])==532 and data['edges']==len(b['transitions'])==1404,'graph size')
    v=data['counts']
    require(v['structural edge witness']['tested']==data['edges'],'edge exercise')
    require(v['structural answer witness']['tested']==3*data['contexts'],'question exercise')
    require(all(0<=x['tested']==x['passed'] for x in v.values()) and not data['misses'],'structure')
    require(sum(x['tested'] for x in v.values())==data['observedChecks']==31876,'structural examples')
    ledger=read(BASE/'data/ledger.json')
    require(ledger['target']==3000 and not ledger['final_holdout_committed'],'milestone')
    require(all(ledger[k]==0 for k in ('registered','attempted','admitted','all_reports_returned')),'unearned trial credit')
    print('verified frozen graphs, structural arithmetic and empty trial ledger')

if __name__=='__main__':check_graph()
