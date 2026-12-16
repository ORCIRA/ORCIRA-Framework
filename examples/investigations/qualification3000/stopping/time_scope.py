"""Research check for the time component of a statement. No graph changes.

Each observation describes an already assessed effective state at one tick
or throughout [start, end). Caller supplies a common time scale, the exact
proposition binding and the set of current cited evidence IDs. An alert,
an event time alone or a proposed policy is not an effective-state source.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Observation:
    record: str
    binding: str
    start: int
    end: int | None
    applies: bool

def temporal_support(binding, start, end, cited_current, observations):
    """Support at an instant or for 'applies throughout'. Gaps stay unknown."""
    if not binding or type(start) is not int or (end is not None and (type(end) is not int or end<=start)):
        raise ValueError('invalid time or scope')
    yes=[];no=[]
    for item in observations:
        if not item.record or item.record not in cited_current or item.binding!=binding:
            continue
        if type(item.start) is not int or type(item.applies) is not bool or (
                item.end is not None and (type(item.end) is not int or item.end<=item.start)):
            raise ValueError('invalid observation')
        if end is None:
            covers=item.start==start if item.end is None else item.start<=start<item.end
            if covers:(yes if item.applies else no).append((start,None))
        elif item.end is None:
            if start<=item.start<end:(yes if item.applies else no).append((item.start,None))
        elif max(start,item.start)<min(end,item.end):
            (yes if item.applies else no).append((max(start,item.start),min(end,item.end)))
    def overlap(a,b):
        s,t=a
        u,v=b
        if t is None:return s==u if v is None else u<=s<v
        if v is None:return s<=u<t
        return max(s,u)<min(t,v)
    if any(overlap(a,b) for a in yes for b in no):return 'unknown'
    if no:return 'no'
    if end is None:return 'yes' if yes else 'unknown'
    through=start
    for s,t in sorted((s,t) for s,t in yes if t is not None):
        if s>through:break
        through=max(through,t)
    return 'yes' if through==end else 'unknown'
