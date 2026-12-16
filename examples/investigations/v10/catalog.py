"""Factor specialist definitions. Dispatch only over exact pairs of context IDs."""
from copy import deepcopy
from collections import defaultdict,Counter
from itertools import product
from pathlib import Path
import json
PREFIX='urn:orcira:core:'
def short(s):return s.removeprefix(PREFIX)
def triple(e):return short(e['sourceQuestionId']),e['guardOutcome'],short(e['targetQuestionId'])
def rule(q):return (q['metadata']['source']['references'] or [{}])[0].get('rule',short(q['id']))
def name(q):
    typ=rule(q)
    return q['metadata']['domain']+'/'+typ[9:] if typ.startswith('restored-') else short(q['id'])
def split(q):
    template=deepcopy(q)
    m=template['metadata']
    k=m.pop('displayId')
    assert template.pop('id')==PREFIX+k
    variant={'id':k}
    for field in ('resumePrerequisites','entryMode'):
        if field in m:variant[field]=m.pop(field)
    if rule(q).startswith('restored-'):
        topic=m['title'].split(': ',1)[1].split(' · ')[0]
        variant['topic']=topic
        ref=m['source']['references'][0]
        assert ref.pop('nodeId')==k
        m['title']=m['title'].replace(topic,'{topic}')
        for d,key in ((template,'prompt'),(template,'proposition'),(ref,'predicate')):
            d[key]=d[key].replace(topic.replace('Api ','API '),'{label}').replace(topic.lower(),'{topicLower}')
    return template,variant
def restore(template,v):
    q=deepcopy(template)
    m=q['metadata']
    k=v['id']
    q['id']=PREFIX+k
    m['displayId']=k
    for field in ('resumePrerequisites','entryMode'):
        if field in v:m[field]=v[field]
    if 'topic' in v:
        topic=v['topic']
        ref=m['source']['references'][0]
        ref['nodeId']=k
        m['title']=m['title'].replace('{topic}',topic)
        for d,key in ((q,'prompt'),(q,'proposition'),(ref,'predicate')):
            d[key]=d[key].replace('{label}',topic.replace('Api ','API ')).replace('{topicLower}',topic.lower())
    return q
def factor(g):
    families={}
    keys={}
    for q in g['questions']:
        template,v=split(q)
        key=name(q)
        group=families.setdefault(key,dict(test=template,contexts=[]))
        if group['test']!=template:
            raise ValueError('Non-equivalent tests in '+key+' at '+v['id'])
        group['contexts'].append(v)
        keys[v['id']]=key
    rules={}
    for e in g['transitions']:
        s,a,t=triple(e)
        row=rules.setdefault((keys[s],a,keys[t]),dict(source=keys[s],answer=a,target=keys[t],routes=[]))
        row['routes'].append(dict(id=short(e['id']),source=s,target=t,requirements=e['metadata']))
    # Preserve the operational order in the exchange definition.
    header={k:v for k,v in g.items() if k not in ('questions','transitions')}
    return dict(header=header,tests=families,links=list(rules.values()),questionOrder=list(keys),
                routeOrder=[short(e['id']) for e in g['transitions']])
def compile_graph(c):
    qmap={};emap={};index={};seen=set()
    for key,f in c['tests'].items():
        for v in f['contexts']:
            k=v['id']
            q=restore(f['test'],v)
            assert name(q)==key and k not in qmap
            qmap[k]=q;index[k]=key
    for link in c['links']:
        for r in link['routes']:
            s,t,a,k=r['source'],r['target'],link['answer'],r['id']
            assert index[s]==link['source'] and index[t]==link['target']
            assert (s,a,t) not in seen and k not in emap
            seen.add((s,a,t))
            emap[k]=dict(id=PREFIX+k,sourceQuestionId=PREFIX+s,guardOutcome=a,
                         targetQuestionId=PREFIX+t,metadata=r['requirements'])
    assert Counter(qmap.keys())==Counter(c['questionOrder'])
    assert Counter(emap.keys())==Counter(c['routeOrder'])
    return dict(**c['header'],questions=[qmap[k] for k in c['questionOrder']],transitions=[emap[k] for k in c['routeOrder']])
def analyze(g):
    c=factor(g)
    assert compile_graph(c)==g
    naive=set()
    for l in c['links']:
        for s,t in product(*(c['tests'][l[k]]['contexts'] for k in ['source','target'])):
            naive.add((s['id'],l['answer'],t['id']))
    edges=set(map(triple,g['transitions']))
    assert edges <= naive
    return dict(tests=len(c['tests']),groups=len(c['links']),expanded=len(edges),unlicensedPairs=len(naive-edges))
