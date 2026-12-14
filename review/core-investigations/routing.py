"""Read-only comparison of ORCIRA v3 and its source contracts. Run with python3 -B."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import json, sys
root = Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
sys.dont_write_bytecode = True
sys.path.insert(0,str(root/'scripts'))
from semantic_graph_review import ready_leads
from contextual_routing import eligible_discoveries
d = root/'drafts/core'
v = root/'examples/investigations/v3'
def load(file): return json.loads(file.read_bytes())
def digest(file): return sha256(file.read_bytes()).hexdigest()
base,criteria,profile,catalog,core=map(load,[d/'tensor.core.graph.json',d/'entry-evidence-criteria.json',d/'event-profiles/definitions.json',d/'event-profiles/catalog.json',v/'core.definition.json'])
print('definition',core['version'], digest(v/'core.definition.json'))
for pin in core['metadata']['sources'].values(): assert digest(root/pin['path']) == pin['sha256']
assert digest(d/'tensor.core.graph.json')==criteria['graphSha256']==catalog['graphSha256']==profile['graphSha256']
assert digest(d/'entry-evidence-criteria.json')==catalog['criteriaSha256']
pref = 'urn:orcira:core:'
R=criteria['nodes']
P=profile['profiles']
N={n['id']:n for n in base['nodes']}
B={e['id']:e for e in base['edges']}
Q={q['id'].removeprefix(pref):q for q in core['questions']}
E={t['id'].removeprefix(pref):t for t in core['transitions']}
assert len(E)==len(core['transitions']) and len(Q)==len(core['questions'])
assert [pref+n for n in base['entryNodeIds']] == core['entryQuestionIds']
assert set(N)==set(R)<=set(Q)
for n,r in R.items():
 q=Q[n]
 assert q['prompt']==r['predicate']==N[n]['text']
 assert q['assessmentCriteria']==criteria['rules'][r['rule']]
 assert q['metadata']['domain']==r['domain']
 assert set(q['parameters']) == set(r['boundSubjectFields'])|{'window','subject'}
 assert all(q['parameters'][k]['bindsTo']=='subject:'+k for k in r['boundSubjectFields'])
def role(n):return R[n].get('assessmentKind',R[n]['role'])
def cross(s,t):return Q[s]['metadata']['domain']!=Q[t]['metadata']['domain']
targets = {}
def allow(kind,yes,no='unresolved',unknown='unresolved'):
 for k in kind.split():
  targets[k] = dict(yes=yes.split(),no=no.split(),unknown=unknown.split())
allow('entry','primaryValidation','exclusion','alternate')
allow('alternate','independentValidation')
allow('event-match','primaryValidation corroboration baseline','assessed')
allow('provenance corroboration','hypothesis classification')
allow('primaryValidation independentValidation','classification')
allow('baseline','classification','classification')
allow('classification hypothesis','scope scope-bound additional-entities dependencies','refuted')
allow('scope scope-bound','correlation temporal')
allow('dependencies additional-entities','correlation identifier-relation','assessed')
allow('identifier-relation temporal correlation','behavior-pattern attribution technical-source','assessed')
allow('attribution behavior-pattern technical-source','metric-change impact additional-impact','assessed')
allow('impact','assessed','assessed')
allow('metric-change additional-impact','retention','retention')
leadKinds={'cross-domain-lead':('yes','entry'),'independent-validation':('yes','independentValidation'),'independent-search':('no','alternate'),'bounded-handoff':('unknown','unresolved')}
preserve=set('definitionIdentity questionIdentity subjectBindings timeContext parameterBindings eventProfile evidenceReferences assessmentHistory originDecision'.split())
orig=Counter()
links=[]
triples=defaultdict(set)
extra=[]
for tid,e in E.items():
 s,a,t=e['sourceQuestionId'].removeprefix(pref),e['guardOutcome'],e['targetQuestionId'].removeprefix(pref)
 assert tid==f'{s}-{a}-{t}' and a in {'yes','no','unknown'} and s in Q and t in Q
 if tid not in B:
  assert 'sourceEdgeId' not in e.get('metadata',{})
  extra.append((s,a,t))
  triples[s,t].add(a)
  continue
 assert e['metadata']['sourceEdgeId']==tid
 b=B[tid]
 assert (s,a,t)==(b['source'],b['decision'],b['target'])
 ext=b['extensions']
 c=ext['tensor:routeContext']
 assert c['sameDomain']==(not cross(s,t)) and c['targetInstance']=='fresh' and c['targetAssessment']=='independent' and c['targetContext']=='bind-explicitly' and set(c['preserve'])==preserve
 adapter=ext.get('tensor:contextAdapter')
 if adapter:
  assert adapter['recheckPrerequisites'] and adapter['focus']==R[s]['sourceFacet']
  orig['adapters']+=1
 lead=ext.get('tensor:investigativeLead')
 if not lead:
  assert not cross(s,t) and role(t) in targets[role(s)][a],(tid,role(s),role(t))
  orig['continuations']+=1
  continue
 k=lead['kind']
 assert (a,role(t))==leadKinds[k] and cross(s,t)==(k=='cross-domain-lead')
 assert lead['preserveSourceAssessment'] and lead['independentTargetAssessment']
 assert lead['sourceDomain']==R[s]['domain'] and lead['targetDomain']==R[t]['domain']
 assert lead['targetQuestionId']==t and lead['targetProposition']==R[t]['predicate'] and lead['targetBindingFields']==R[t]['boundSubjectFields']
 assert set(lead['targetProfiles'])=={p for p in P if t in P[p]}
 for p,m in lead['targetProfiles'].items():
  r=P[p][t]
  assert (m['questionId'],m['version'],m['bindings'])==(r['id'],r['profileVersion'],r['boundSubjectFields'])
  assert m['proposition']==catalog['profiles'][p]['proposition']
  links.append((p,t,m['bindings']==R[t]['boundSubjectFields']))
 orig[k]+=1
assert set(B)<=set(E)
print('direct questions, routes',len(N),len(B),orig)
print('entry prereqs',Counter(tuple(R[n].get('resumePrerequisites',[])) for n in base['entryNodeIds']))
print('new by handoff/cross/guard',Counter((t=='handoff',cross(s,t),a) for s,a,t in extra))
print('new observations requiring discovery or own basis',[(s,a,t) for s,a,t in extra if t!='handoff' and cross(s,t) and a!='yes'])
print('new all-answer pairs',[pair for pair,g in triples.items() if len(g)==3])
print('profiles, target choices, same field names',len(P),len(links),sum(same for _,_,same in links))
defs=Counter()
for p,ps in P.items():
 for n,pq in ps.items():
  assert pq['graphNodeId']==n and pq['rule']==R[n]['rule'] and pq['profileId']==p and pq['profileVersion']==profile['version']
  assert pq['id']==f"urn:tensor:event-profile:{p}:{profile['version']}:{n}" and pq['requiredInterpretationDependency']==pq['id'].rsplit(':',1)[0]
  assert pq['boundSubjectFields']==catalog['profiles'][p]['bindings']
  defs[(pq['boundSubjectFields']==R[n]['boundSubjectFields'],pq['predicate']==R[n]['predicate'])]+=1
 for e in B.values():
  if e['source'] in ps and not cross(e['source'],e['target']): assert e['target'] in ps
print('profile questions by equality of fields and predicate',defs)
print('unique graph IDs qualified by profiles',len(set().union(*P.values())))
D={o['id']:o for n in N.values() for o in n['extensions'].get('tensor:discoveryOptions',[])}
for oid,o in D.items():
 s,t=o['source'],o['target']
 assert oid==f'{s}-discover-{t}' and o['origin']=='newLead' and o['answerGuard'] is None
 assert (o['sourceDomain'],o['targetDomain'])==(R[s]['domain'],R[t]['domain'])
print('independent options',len(D),'cross',sum(cross(o['source'],o['target']) for o in D.values()))
selected=Counter()
decisions=Counter()
for f in sorted(v.glob('*.record.json')):
 for e in load(f)['entries']:
  if e['type']=='Decision' and e.get('selections'):
   selected.update(t['transitionId'].removeprefix(pref) for t in e['selections'])
   decisions[e.get('selectedInputIds')==[e['selectedAssessmentId']]]+=1
print('decisions citing just source assessment',decisions,'unique routes',len(selected),'total',sum(selected.values()),'base',set(selected)&set(B))
def subject(n,side):
 r=R[n]
 return {'nodeId':n,'questionId':n,'domain':r['domain'],'graphVersion':base['version'],'bindings':{k:f'{side}:{k}' for k in r['boundSubjectFields']},'interval':{'start':'2026-10-13T09:00:00Z','end':'2026-10-13T10:00:00Z'}}
def ctx(s,t,a):
 src=dict(subject(s,'old'),answer=a,evidenceRefs=['receipt:source'],rationale='Independent examination of the defined source.',materialOrigins=['old'],recordIds=['record:primary'])
 dst=dict(subject(t,'new' if cross(s,t) else 'old'),discoveryEvidenceRefs=['receipt:new'],discoveryRationale='Independent material identifies this precise target context.',method='Examine the case record within these bounds.',evidenceRefs=['receipt:new'],recordId='record:secondary',materialOrigin='new',materialDescription='Separately originating evidence.',gapDescription='Unresolved original coverage.')
 return {'_source':src,t:dst}
checks=Counter()
for e in B.values():
 if 'tensor:investigativeLead' not in e['extensions']: continue
 s,t,a=e['source'],e['target'],e['decision']
 context=ctx(s,t,a)
 assert e['id'] in ready_leads(base,s,a,context),e['id']
 checks['eligible']+=1
 context['_source']['questionId']='different-question'
 if e['id'] in ready_leads(base,s,a,context):checks['conflicting-source-question-accepted']+=1
print('offline answer leads',checks,flush=True)
checks=Counter()
for oid,o in D.items():
 s,t=o['source'],o['target']
 context=ctx(s,t,'unknown')
 assert oid in eligible_discoveries(base,s,'unknown',context),oid
 checks['eligible']+=1
 context['_source']['questionId']='different-question'
 if oid in eligible_discoveries(base,s,'unknown',context):checks['conflicting-source-question-accepted']+=1
print('offline discoveries',checks)
