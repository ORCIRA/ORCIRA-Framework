"""A local ticket does not identify a global incident. No admission on an unknown."""
from collections import defaultdict

def components(equivalences):
    graph=defaultdict(set)
    for x,y in equivalences:
        if not x or not y:raise ValueError('blank alias')
        graph[x].add(y)
        graph[y].add(x)
    names={}
    for x in graph:
        if x in names:continue
        pending=[x]
        group=set()
        while pending:
            y=pending.pop()
            if y in group:continue
            group.add(y)
            pending.extend(graph[y]-group)
        label=min(group)
        names.update(dict.fromkeys(group,label))
    return names

def incident(first,second,aliases,*,exhaustive=False):
    """Compare independently verified global receipts with a single-root contract."""
    names=components(aliases)
    def resolve(collection):
        if not collection or any(not s for s in collection):return None
        codes={names.get(s,s) for s in collection}
        return next(iter(codes)) if len(codes)==1 else None
    a,b=resolve(first),resolve(second)
    if a is None or b is None:return 'u'
    if a==b:return 'y'
    return 'n' if exhaustive else 'u'

def disposition(origin,mechanism):
    if origin not in ('y','u','n') or mechanism not in ('y','u','n'):raise ValueError('comparison')
    if origin=='y':return 'same event'
    if origin=='u' or mechanism=='u':return 'unresolved'
    return 'reused scenario' if mechanism=='y' else 'separate causes'

def merge_constraints(records,relations):
    """Connected holds are propagated. No automatic split approval, even between components."""
    rows=list(records)
    if len(rows)!=len(set(rows)) or not all(rows):raise ValueError('record identifiers')
    flags=defaultdict(set)
    edges=[]
    for left,right,reason in relations:
        if left not in rows or right not in rows or left==right:raise ValueError('invalid pair')
        if reason not in ('event','scenario','organization','provider','protected subject','unresolved'):
            raise ValueError('unknown evidence type')
        edges.append((left,right))
        flags[left].add(reason)
        flags[right].add(reason)
    labels=components(edges)
    clusters=defaultdict(set)
    for k in rows:clusters[labels.get(k,k)].add(k)
    return {tag:dict(members=sorted(v),alerts=sorted(set.union(*(flags[k] for k in v))),
                     admitted=False) for tag,v in sorted(clusters.items())}
