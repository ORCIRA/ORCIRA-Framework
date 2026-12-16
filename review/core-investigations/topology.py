"""Directed, guard-aware structural inventory. No inference of case semantics."""
import collections as co, hashlib, json, sys
from itertools import combinations
from pathlib import Path

root = Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
path = root / "examples/investigations/v3/core.definition.json"
d = json.loads(path.read_bytes())
c = json.loads((root/'drafts/core/entry-evidence-criteria.json').read_bytes())['nodes']
raw = json.loads((root/'drafts/core/tensor.core.graph.json').read_bytes())
print(path, d['version'], hashlib.sha256(path.read_bytes()).hexdigest())
for pin in d['metadata']['sources'].values():
    assert hashlib.sha256((root / pin['path']).read_bytes()).hexdigest()==pin['sha256'], pin['path']
def short(s):
    return s.rsplit(':',1)[-1]
def key(s):
    return int(s[1:]) if s[1:].isdigit() else 1000
def summarize(s):
    ss = sorted(s, key=lambda x:(key(x),x))
    return str(len(s)) + ' ' + ' '.join(ss[:16]) + (' ...' if len(ss)>16 else '')
def cnt(values):
    return dict(sorted(co.Counter(values).items()))
questions = {short(q['id']):q['metadata'] for q in d['questions']}
edges=[(short(e['sourceQuestionId']),e['guardOutcome'],short(e['targetQuestionId'])) for e in d['transitions']]
E=set(map(short,d['entryQuestionIds']))
Q=set(questions)
H={'Q'+str(i) for i in range(1,8)}
G=['yes','no','unknown']
print('total, unique nodes', len(d['questions']),len(Q),'entry count',len(E),'bad entry',E-Q,'bad ends',set(x for s,g,t in edges for x in [s,t])-Q)
print('total, unique transition IDs, triples, directed pairs',len(edges), len(set(e['id'] for e in d['transitions'])),len(set(edges)),len(set((s,t) for s,g,t in edges)))
print('guards',cnt(g for s,g,t in edges))
print('resume criteria',cnt((q in E,bool(r.get('resumePrerequisites'))) for q,r in c.items() if r['role']=='restored'))
B=set(c)
F=[(e['source'],e['decision'],e['target']) for e in raw['edges']]
print('base edges',len(F),'lost',len(set(F)-set(edges)),'new',len(set(edges)-set(F)), 'internal new',[(s,g,t) for s,g,t in set(edges)-set(F) if s in B and t in B])
print('new nodes',summarize(Q-B))
def graph(V,edges,guard=None):
    out={q:set() for q in V}
    rev={q:set() for q in V}
    for s,g,t in edges:
        if guard is None or g==guard:
            out[s].add(t)
            rev[t].add(s)
    return out,rev

def reach(start,out,exclude=set()):
    seen=set(start)-exclude
    todo=list(seen)
    while todo:
        for t in out[todo.pop()]-seen-exclude:
            seen.add(t)
            todo.append(t)
    return seen
def scc(V,out,rev):
    seen=set()
    order=[]
    def dfs(q):
        if q in seen:
            return
        seen.add(q)
        for t in out[q]:
            dfs(t)
        order.append(q)
    for q in V:
        dfs(q)
    groups=[]
    while order:
        q=order.pop()
        if q in seen:
            block=reach({q},rev,V-seen)
            seen-=block
            groups.append(block)
    return sorted(groups,key=lambda block:-len(block))
def dist(start,out):
    todo=co.deque(start)
    ds={q:0 for q in start}
    while todo:
        q=todo.popleft()
        for t in out[q]-ds.keys():
            ds[t]=ds[q]+1
            todo.append(t)
    return ds

def inspect(V,edges):
    out,rev=graph(V,edges)
    T={q for q in V if not out[q]}
    M={q for q in V if questions[q]['archetype']=='terminal'}
    S={q for q in V if not rev[q]}
    R=reach(H,out)
    print('terminal count',len(T),'type mismatch',summarize(T^M),'unreachable terminal',summarize(V-reach(T,rev)))
    print('heads',summarize(S),'heads-minus-entries',summarize(S-E),'entries-with-inbound',summarize((E&V)-S))
    print('in, out',cnt(len(rev[q]) for q in V),cnt(len(out[q]) for q in V))
    print('reachable via all entries',len(reach(E&V,out)), 'via Q1..7',len(R),'missed by all',summarize(V-reach(E&V,out)),'via Q1..7 missed',cnt(c.get(q,{}).get('role','extra') for q in V-R))
    print('reach from Q1..7 separately', {q:len(reach({q},out)) for q in sorted(H)})
    print('edges reachable via seven',sum(s in R for s,g,t in edges),'terminals reachable via seven',len(T&R))
    print('distance to nearest terminal',cnt(dist(T,rev).values()),'distance from seven',cnt(dist(H,out).values()))
    print('top inbound',sorted(((len(rev[q]),q) for q in V),reverse=True)[:14])
    print('top outbound', sorted(((len(out[q]),q) for q in V),reverse=True)[:14])
    by={q:{g:set() for g in G} for q in V}
    for s,g,t in edges:
        by[s][g].add(t)
    print('equal outcome destinations all',sum(len(set(map(frozenset,by[q].values())))==1 for q in V-T),'no = unknown',sum(by[q]['no']==by[q]['unknown'] for q in V-T))
    print('all choices',cnt(len(by[q][g]) for q in V-T for g in G))
    for g in [None]+G:
        o,r=graph(V,edges,g)
        parts=scc(V,o,r)
        cyclic=[b for b in parts if len(b)>1 or next(iter(b)) in o[next(iter(b))]]
        print('guard',g,'SCC count',len(parts),'cyclic',cnt(map(len,cyclic)),'self-loops',summarize([q for q in V if q in o[q]]),'nodes w/o path to T',summarize(V-reach(T,r)))
        if g is None:
            print('weak components',len(scc(V,{q:out[q]|rev[q] for q in V},{q:out[q]|rev[q] for q in V})))
            print('largest cyclic',summarize(parts[0]),cnt(c.get(q,{}).get('role','extra') for q in parts[0]))
        else:
            print('nonterminal fanout',cnt(len(o[q]) for q in V-T), 'reach via seven',len(reach(H,o)))
    win=T.copy()
    while True:
        nxt=win | {q for q in V-win if all(by[q][g]&win for g in G)}
        if win==nxt: break
        win=nxt
    print('no strategy to force terminal against arbitrary outcomes',summarize(V-win))
    for starts in (H,E&V):
        cuts={q:reach(starts,out)-reach(starts,out,{q})-{q} for q in V}
        print('lost others by one cut',len(starts),cnt(len(s) for s in cuts.values()), sorted(((len(s),q) for q,s in cuts.items()), reverse=True)[:8])
    print('forced to cross one nonterminal before any terminal',sorted(((len(V-reach(T,rev,{q})-{q}),q) for q in V-T),reverse=True)[:7])
    print('domain edges',cnt(questions[s]['domain']!=questions[t]['domain'] for s,g,t in edges),'domain directions',len(set((questions[s]['domain'],questions[t]['domain']) for s,g,t in edges if questions[s]['domain']!=questions[t]['domain'])))
    print('reciprocal pairs',len({tuple(sorted((s,t))) for s,g,t in edges if s in out[t]}))
    return out,rev,by,T,R
print('BASE')
inspect(B,F)
print('V3')
out,rev,by,T,R=inspect(Q,edges)
for q in sorted(H| (Q-B),key=lambda x:(key(x),x)):
    print(q, *(g+' '+','.join(sorted(by[q][g])) for g in G))
print("V3 COMPONENTS")
u={q:out[q]|rev[q] for q in Q}
for group in sorted(scc(Q,u,u),key=lambda b:(-len(b),min(map(key,b)))):
    print('weak',summarize(group),'entries',len(group&E),'terminals',len(group&T),'edges',sum(s in group for s,g,t in edges))
print('all-unknown 2-cycle', [sorted(p) for p in scc(Q,*graph(Q,edges,'unknown')) if len(p)>1])
for q in ['Q1','Q4','Q95','Q6']:
    print('excluding',q,'lost from all entries',summarize(Q-reach(E,out,{q})-{q}))
print('sole two-step',sorted(Q-T-set(q for q in Q if out[q]&T)))
for s,g,t in edges:
    if s in out[t]:
        print('two-way',s,g,t)
print('no same unknown',cnt((c.get(q,{}).get('rule','extra'),tuple(sorted(c.get(x,{}).get('role','extra') for x in by[q]['no']))) for q in Q-T if by[q]['no']==by[q]['unknown']))
print('terminal transitions',cnt((g,c.get(t,{}).get('role','extra')) for s,g,t in edges if t in T))
print('restored entry conditions',cnt((x.get('assessmentKind'),len(x.get('resumePrerequisites',[]))) for q,x in c.items() if q in E and x['role']=='restored'))
print('V3 MODELS')
discovery=[(opt['source'],'newLead',opt['target']) for n in raw['nodes'] for opt in n['extensions'].get('tensor:discoveryOptions',[])]
print('discovery',len(discovery),'sources',len(set(s for s,g,t in discovery)),'targets',summarize(set(t for s,g,t in discovery)),'new pairs',sum(t not in out[s] for s,g,t in discovery),'reach if included',len(reach(H,graph(Q,edges+discovery)[0])))
print('route extensions',cnt(k for edge in raw['edges'] for k in edge['extensions']))
print('v3 count of discovery, routeContext, resumePrerequisites, contextAdapter, sourceEdgeId', [json.dumps(d).count(k) for k in ('discoveryOptions','routeContext','resumePrerequisites','contextAdapter','sourceEdgeId')])
print('condition grouping v3 and base')
for triples in (edges,F):
    pair=co.defaultdict(set)
    for s,g,t in triples:
        pair[s,t].add(g)
    print(cnt(len(v) for v in pair.values()), 'shared all',sorted(p for p,v in pair.items() if len(v)==3))
print('nonterminal routing to terminal counts by guard',[(g,sum(bool(by[q][g]&T) for q in Q-T), sum(by[q][g]<=T for q in Q-T)) for g in G])
print('cross-domain directions missing',sorted({(a,b) for a in set(q['domain'] for q in questions.values()) for b in set(q['domain'] for q in questions.values()) if a!=b}-{(questions[s]['domain'],questions[t]['domain']) for s,g,t in edges}))
print('edges per region',cnt((s in R,t in R) for s,g,t in edges))
print('primary and zero-prereq starts reach',len(reach(H|{q for q in E-H if not c[q]['resumePrerequisites']},out)))
print('resumption starts prerequisite counts',cnt(len(c[q]['resumePrerequisites']) for q in E-H))
print('domain of upstream to R',cnt((c[s]['assessmentKind'],c.get(t,{}).get('role','extra')) for s,g,t in edges if s not in R and t in R))
print('global exits after deleting unresolved+h/o',summarize((Q-T)-reach(T-{'handoff'}-{f'Q{i}' for i in range(596,603)},rev)))
print('Q1-7 reach without handoff + approval',len(reach(H,out,{'approval','handoff'})))
print('V3 EXAMPLES')
caseq={}
selected={}
seen_q=co.Counter()
seen_e=co.Counter()
record_instances=record_assessments=0
all_ids={short(x['id']) for x in d['transitions']}
original_ids={x['id'] for x in raw['edges']}
for record in sorted(path.parent.glob('*.record.json')):
    items=json.loads(record.read_bytes())['entries']
    name=record.name.split('.')[0]
    inst={x['id']:short(x['questionId']) for x in items if x['type']=='QuestionInstance'}
    record_instances+=len(inst)
    record_assessments+=sum(x['type']=='Assessment' for x in items)
    choices=[s for x in items if x['type']=='Decision' for s in x.get('selections',[])]
    selected[name]={short(s['transitionId']) for s in choices}
    assert selected[name]<=all_ids
    seen_e.update(selected[name])
    caseq[name]=set(inst.values())
    seen_q.update(caseq[name])
    print(name,len(inst),len(choices),'base IDs',sorted(selected[name]&original_ids))
print('records',len(caseq),'instances',record_instances,'assessments',record_assessments)
print('selected question counts',len(seen_q),dict(sorted(seen_q.items())))
print('distinct selected route counts',len(seen_e),'shared',dict(sorted((x,n) for x,n in seen_e.items() if n>1)),'inherited',sorted(set(seen_e)&original_ids))
print('case pairs sharing at least one route',sum(bool(selected[i]&selected[j]) for i,j in combinations(selected,2)),'of',len(list(combinations(selected,2))))
print('AUDIT CHECKS')
all_triples={e['id']:(e['sourceQuestionId'],e['guardOutcome'],e['targetQuestionId']) for e in d['transitions']}
for record in sorted(path.parent.glob('*.record.json')):
    entries=json.loads(record.read_bytes())['entries']
    objects={x['id']:x for x in entries}
    for x in entries:
        if x['type']!='Decision':
            continue
        for sel in x.get('selections',[]):
            source=objects[x['targetInstanceId']]['questionId']
            answer=objects[x['selectedAssessmentId']]['outcome']
            target=objects[sel['targetInstanceId']]['questionId']
            assert all_triples[sel['transitionId']]==(source,answer,target)
print('selected triples match all historical decision guards and endpoints')
print('alternative starts yielding a terminal with no earlier transition',summarize(T&E))
print('guarded groups permitting two or more targets by answer', {g:sum(len(by[q][g])>=2 for q in Q) for g in G})
print('unresolved-stop target edges per guard',cnt(g for s,g,t in edges if c.get(t,{}).get('role')=='unresolved'))
print('dominance of Q1 for controller bundle',sorted(Q-reach(E,out,{'Q1'})-{'Q1'}))
print('entry sets all reach the same region',all(reach({q},out)==R for q in H))
print('v3 all primary roots reach only primary region with discovery',reach(H,graph(Q,edges+discovery)[0])==R)
