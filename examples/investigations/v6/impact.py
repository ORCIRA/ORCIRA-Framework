#!/usr/bin/env python3
"""Independent ORCIRA directed topology review. Usage: python3 impact.py DEFINITION OUTPUT [--compare]
No external packages. All reachability counts are optimistic upper bounds over hypothetical
histories. Eligible evidence providers must be reached before their proof can open a resume.
"""
from collections import defaultdict, Counter, deque
from pathlib import Path
import hashlib, json, csv, sys

def short(s): return s.rsplit(':',1)[-1]
def pack(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def join(x):return ' '.join(sorted(x))
def inv(mapping):
    res=defaultdict(list)
    for k,v in mapping.items():res[v].append(k)
    return res
def main(source,out,comparison=False):
    raw=source.read_bytes()
    g=json.loads(raw)
    out.mkdir(parents=True,exist_ok=True)
    Q={short(q['id']):q for q in g['questions']}
    E={short(e['id']):(short(e['sourceQuestionId']),e['guardOutcome'],short(e['targetQuestionId'])) for e in g['transitions']}
    assert len(Q)==len(g['questions']) and len(E)==len(g['transitions']) and E
    assert all(a in Q and b in Q and s in ('yes','no','unknown') for a,s,b in E.values())
    nodes=sorted(Q)
    sys.setrecursionlimit(max(sys.getrecursionlimit(),len(Q)*4+10))
    entries=set(map(short,g['entryQuestionIds']))
    assert entries<=Q.keys()
    meta={k:q['metadata'] for k,q in Q.items()}
    rule={k:(m.get('source',{}).get('references') or [{}])[0].get('rule',k) for k,m in meta.items()}
    shape={k:(m['domain'],tuple(sorted(p['bindsTo'] for p in Q[k]['parameters'].values()))) for k,m in meta.items()}
    needs={k:tuple(sorted(m.get('resumePrerequisites') or [])) for k,m in meta.items()}
    starts={k for k in entries if not needs[k]}
    primary={k for k in starts if rule[k]=='primary-match'}
    families={'matching-record':{'primary-match','independent-match','restored-event-match'},
              'validated-event':{'primary-validation','independent-validation','restored-provenance','restored-corroboration'}}
    required={k:{(shape[k],r) for r in needs[k]} for k in entries-starts}
    providers={k:{(shape[k],r) for r,f in families.items() if rule[k] in f} for k in nodes}
    # Guard alternatives count an original decision only once. A changed-answer
    # return is another visit and cannot justify this same step by itself.
    adj={k:[] for k in nodes}
    incoming={k:[] for k in nodes}
    guard=defaultdict(list)
    for e,(a,s,b) in sorted(E.items()):
        adj[a].append((s,e,b)); incoming[b].append((s,e,a)); guard[a,s].append(e)
    def reachable(seeds,ban=None,allow_resume=True):
        seen=set(seeds); queue=list(seeds); facts=set()
        while True:
            for a in queue:
                facts.update(providers[a])
                for _,e,b in adj[a]:
                    if e!=ban and b not in seen:
                        seen.add(b);queue.append(b)
            if not allow_resume: return seen
            queue=[x for x,pre in required.items() if x not in seen and pre<=facts]
            if not queue:return seen
            seen.update(queue)
    def path(a,b,ban,answer=None):
        queue=deque([(a,())]);seen={a}
        while queue:
            v,p=queue.popleft()
            for s,e,w in adj[v]:
                if e==ban or (not p and answer and s!=answer):continue
                if w==b:return (*p,e)
                if w not in seen:
                    seen.add(w);queue.append((w,(*p,e)))
        return ()
    # Condense strongly connected components, then compute exact reachable
    # ordered pairs (including reflexivity) by a reverse topological bitset pass.
    idx={v:i for i,v in enumerate(nodes)}
    def topology(ban=None):
        order={};low={};stack=[];on=set();components=[];which={}
        def visit(a):
            low[a]=order[a]=len(order)
            stack.append(a);on.add(a)
            for _,e,b in adj[a]:
                if e==ban:continue
                if b not in order:
                    visit(b);low[a]=min(low[a],low[b])
                elif b in on:low[a]=min(low[a],order[b])
            if low[a]==order[a]:
                group=[]
                while True:
                    x=stack.pop();group.append(x);on.remove(x);which[x]=len(components)
                    if x==a:break
                components.append(group)
        for a in nodes:
            if a not in order: visit(a)
        reach=[];cycle=set();members=set();pairs=0
        for i,group in enumerate(components):
            bits=0
            for a in group:
                bits |= 1<<idx[a]
                for _,e,b in adj[a]:
                    if e==ban:continue
                    if which[b]==i:
                        cycle.add(e);members.add(a)
                    else:
                        assert which[b]<i
                        bits |= reach[which[b]]
            reach.append(bits);pairs+=bits.bit_count()*len(group)
        return pairs-len(nodes),cycle,members,len(components)
    # Preserve answer labels, multiplicities and full question contracts. Refine
    # future behavior with and without entry mode and previous neighborhood.
    keys=('prompt','proposition','parameters','applicabilityCriteria','assessmentCriteria','evidenceRequirements')
    initial={k:pack(([Q[k].get(f) for f in keys],shape[k],rule[k],needs[k],meta[k].get('assessmentEvidence'))) for k in nodes}
    def classes(bidirectional):
        colors={k:(initial[k],(k in entries) if bidirectional else None) for k in nodes}
        while True:
            palette={};new={}
            for k in nodes:
                sig=(colors[k],tuple(sorted((s,colors[b]) for s,e,b in adj[k])),
                     tuple(sorted((s,colors[a]) for s,e,a in incoming[k])) if bidirectional else ())
                new[k]=palette.setdefault(sig,len(palette))
            if len(palette)==len(set(colors.values())):return new
            colors=new
    future=classes(False);both=classes(True)
    def repeated(groups):return [v for v in inv(groups).values() if len(v)>1]
    relation=inv({e:(future[a],s,future[b]) for e,(a,s,b) in E.items()})
    full=reachable(starts);basic=reachable(starts,allow_resume=False)
    head=reachable(primary);hops=reachable(primary,allow_resume=False)
    pairs,cycles,members,comps=topology()
    def missing_independence():
        gaps=[]
        for a in sorted(primary):
            for s,e,b in adj[a]:
                if rule[b]!='independent-validation':continue
                for w in nodes:
                    if rule[w]!='independent-match' or shape[w]!=shape[a]:continue
                    if any(v==w and x==s for x,_,v in adj[a]):continue
                    if any(x=='yes' and v==b for x,_,v in adj[w]):
                        gaps.append(dict(existing=e,from_question=a,after=s,to_question=w,then_if_yes=b))
        return gaps
    gap=missing_independence()
    gap_edge={z['existing']:z['to_question'] for z in gap}
    rows=[]
    for edge,(a,s,b) in sorted(E.items()):
        same=path(a,b,edge,s);any_guard=same or path(a,b,edge)
        pp,cc,mm,ss=topology(edge)
        assert cc<=cycles and mm<=members and pp<=pairs
        assert (pp==pairs)==(bool(any_guard) or a==b)
        if edge not in cycles: assert cc==cycles and mm==members and ss==comps
        f=full-reachable(starts,edge);d=basic-reachable(starts,edge,False)
        p=head-reachable(primary,edge);h=hops-reachable(primary,edge,False)
        group=relation[future[a],s,future[b]]
        peers=[other for other in group if other!=edge]
        sibling=[other for other in peers if E[other][0]==a]
        # This field is a prompt to review analogous answers, not a permission to add edges.
        guards_to_b={x for x,_,v in adj[a] if v==b}
        flags=[]
        if edge in gap_edge: flags.append('review-independent-match-'+gap_edge[edge])
        if len(guards_to_b)==2:flags.append('check-omitted-answer-'+join({'yes','no','unknown'}-guards_to_b))
        if sibling:flags.append('compare-forward-equivalent-target')
        if s!='yes' and meta[a]['domain']!=meta[b]['domain']:flags.append('review-cross-domain-evidence')
        if f:flags.append('unique-access')
        if (cycles-cc)-{edge}:flags.append('cycle-bottleneck')
        rows.append(dict(edge=edge,source=a,answer=s,target=b,
            fresh_plus_resume_loss=len(f),lost_questions=join(f),fresh_only_loss=len(d),primary_plus_resume_loss=len(p),
            primary_only_loss=len(h),ordered_pairs_lost=pairs-pp,on_cycle=int(edge in cycles),
            other_cyclic_edges_lost=len((cycles-cc)-{edge}),cyclic_questions_lost=len(members-mm),strong_components_added=ss-comps,
            alternative='same-answer' if same else 'different-answer-only' if any_guard else 'none',
            same_answer_route=' '.join(same),other_answer_route='' if same else ' '.join(any_guard),
            equivalent_future_edges=join(peers),equivalent_same_source=join(sibling),review_signals=' '.join(flags)))
    summary=dict(version=g['version'],sha256=hashlib.sha256(raw).hexdigest(),questions=len(Q),transitions=len(E),
        starts=len(starts),resumes=len(required),primary=len(primary),fresh_with_resumes=len(full),fresh_only=len(basic),
        primary_with_resumes=len(head),primary_only=len(hops),unreachable=sorted(set(nodes)-full),
        unsupported_resume_keys=sorted(set(r for _,requirements in required.items() for _,r in requirements)-families.keys()),
        directed_nonreflexive_pairs=pairs,strong_components=comps,cyclic_edges=len(cycles),cyclic_questions=len(members),
        alternatives=dict(Counter(z['alternative'] for z in rows)),
        removals_with_nonzero_impact={k:sum(bool(z[k]) for z in rows) for k in
            ['fresh_plus_resume_loss','fresh_only_loss','primary_plus_resume_loss','primary_only_loss','ordered_pairs_lost',
             'other_cyclic_edges_lost','cyclic_questions_lost','strong_components_added','equivalent_future_edges','equivalent_same_source']},
        greatest_losses={k:[(z['edge'],z[k]) for z in sorted(rows,key=lambda z:-z[k])[:10] if z[k]] for k in
            ['fresh_plus_resume_loss','ordered_pairs_lost','other_cyclic_edges_lost','cyclic_questions_lost']},
        flags=dict(Counter(x for z in rows for x in z['review_signals'].split())),independent_match_gaps=gap,
        same_forward_behavior=repeated(future),same_bidirectional_color=repeated(both),
        notes=[
          'Every row removes exactly one guarded transition. Reach is the union of possible histories. Its upper bound allows a hypothetical Yes for each reachable provider with the same domain and binding shape. Real subject, interval, source and evidence still have to agree.',
          'Only declared entry questions can resume. Repeat to a fixed point starting from fresh questions. A prerequisite cannot bootstrap itself.',
          'Directed pairs count different endpoints over arrows alone, excluding self pairs. A changed source answer is not a substitute for the selected answer. Alternative paths are shortest examples with no repeated intermediate visits. Each new step needs independent support.',
          'Cycle loss columns exclude the deleted transition from the other-edge count. Returns in one step count as a cycle. Strong components are recomputed on all nodes.',
          'Forward classes preserve semantic fields, source rule, bindings, resume keys, direct evidence mode and guarded future multiplicities. Bidirectional refinement also preserves entry eligibility and incoming routes. Neither proves interchangeable identity, provenance or history.',
          'Only two of three answers to the same destination prompts review of the omission. Other gaps can exist. Independent matches are suggested when a direct validation route lacks the corresponding scoped match. A direct shortcut may be useful if independent proof is already available.',
          'This topology calculation ignores extra evidence conditions beyond the listed resume keys. Compare revised graph semantics using the separate evidence checks.'
        ])
    if comparison:
        summary['notes'].append('The optional in-memory variants add the missing Yes edges to independent match. Replacement removes corresponding direct validation shortcuts. Redirect sends each restored event match to the primary match in the same domain in place of primary validation. Dropping refuted removes refuted-stop questions with their incident transitions. New critical transitions use the pre-change ID as a comparison key when endpoints change. Reachable pairs compare surviving endpoints only.')
        # Compute alternate topologies without changing source data or replay pins.
        # Rebuild reach and proof availability against each modified adjacency.
        critical={z["edge"] for z in rows if z["fresh_plus_resume_loss"]}
        def reachable_targets(a,allowed):
            seen={a};todo=[a]
            for v in todo:
                for _,_,b in adj[v]:
                    if b not in seen:seen.add(b);todo.append(b)
            return (seen-{a})&allowed
        before={a:reachable_targets(a,set(nodes)) for a in nodes}
        def alternate(redirect,drop_refuted,drop_shortcut=False):
            nonlocal adj,starts,nodes
            original_adj,original_starts,original_nodes=adj,starts,nodes
            remove={q for q in nodes if drop_refuted and rule[q]=='refuted-stop'}
            nodes=[q for q in original_nodes if q not in remove]
            starts=original_starts-remove
            assert not (required.keys()&remove)
            adj={q:[] for q in nodes}
            removed=[];changed=[];added=[]
            for a in original_nodes:
                for s,e,b in original_adj[a]:
                    if a in remove or b in remove or (drop_shortcut and e in gap_edge):
                        removed.append(e);continue
                    if redirect and rule[a]=='restored-event-match' and rule[b]=='primary-validation':
                        dest,=(q for q in primary if meta[q]['domain']==meta[a]['domain'])
                        changed.append((e,dest));b=dest
                    adj[a].append((s,e,b))
            for item in gap:
                a,s,b=item['from_question'],item['after'],item['to_question']
                x=(s,f'{a}-{s}-{b}',b)
                if not any(val==s and w==b for val,e,w in adj[a]):
                    adj[a].append(x);added.append(x[1])
            new_pairs,new_cyc,new_members,new_comps=topology()
            f=reachable(starts);p=reachable(primary)
            impacted={e:sorted(sub) for a in nodes for _,e,b in adj[a] if (sub:=f-reachable(starts,e))}
            allowed=set(nodes)
            after={a:reachable_targets(a,allowed) for a in nodes}
            assert sum(map(len,after.values()))==new_pairs
            result=dict(nodes=len(nodes),transitions=sum(map(len,adj.values())),retired_questions=sorted(remove),removed_edges=len(removed),
                        redirects=len(changed),added_yes_match=len(added),fresh_with_resumes=len(f),fresh_only=len(reachable(starts,allow_resume=False)),
                        primary_with_resumes=len(p),primary_only=len(reachable(primary,allow_resume=False)),lost_surviving=sorted(full-f-remove),
                        no_longer_primary_reachable=sorted(head-p-remove),cyclic_edges=len(new_cyc),cyclic_questions=len(new_members),
                        out_of_cycles=sorted(members-new_members-remove),new_on_cycles=sorted(new_members-members),
                        directed_nonreflexive_pairs=new_pairs,strong_components=new_comps,
                        edges_whose_removal_loses_questions=len(impacted),
                        newly_critical={e:v for e,v in impacted.items() if e not in critical},
                        previously_critical=sorted(critical-impacted.keys()),
                        surviving_pairs_lost=sum(len((before[a]&allowed)-after[a]) for a in nodes),
                        surviving_pairs_gained=sum(len(after[a]-before[a]) for a in nodes),
                        new_cycle_redirects=[(e,b) for e,b in changed if e in new_cyc and e not in cycles])
            adj,starts,nodes=original_adj,original_starts,original_nodes
            return result
        summary['comparisons']={k:alternate(*params) for k,params in {
            'add_independent_match':(False,False), 'replace_shortcut':(False,False,True),
            'also_redirect_and_drop_refuted':(True,True),'redirect_and_replace_shortcut_and_drop_refuted':(True,True,True)}.items()}
    with (out/'impact.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (out/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    print({k:v for k,v in summary.items() if k not in ('greatest_losses','same_forward_behavior','same_bidirectional_color','notes','independent_match_gaps','comparisons')})
if __name__=='__main__':
    if len(sys.argv) not in (3,4):raise SystemExit('Usage: impact.py DEFINITION OUTPUT_FOLDER [--compare]')
    main(Path(sys.argv[1]),Path(sys.argv[2]),'--compare' in sys.argv[3:])
