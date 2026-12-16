"""Evidence lineage for Core assessments. History is retained after withdrawal."""
from dataclasses import dataclass, field


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def closure(steps, ids):
    stack = list(ids)
    result = set()
    while stack:
        i = stack.pop()
        require(type(i) is int and 1 <= i <= len(steps), 'No such assessment')
        if i not in result:
            result.add(i)
            stack.extend(steps[i-1]['uses'])
    return result


@dataclass
class Evidence:
    steps: list = field(default_factory=list)
    active: dict = field(default_factory=dict)
    retired: set = field(default_factory=set)
    stale: set = field(default_factory=set)

    def add(self, key, text):
        require(key not in self.active and key not in self.retired and text.strip(), 'Use a new source ID')
        self.active[key] = text

    def affected(self, sources=(), findings=()):
        affected = set(findings)
        require(affected <= self.live(), 'Superseded finding')
        for s in self.steps:
            if s['id'] not in self.stale and (set(sources).intersection(s['refs']) or affected.intersection(s['uses'])):
                affected.add(s['id'])
        return affected

    def correct(self, key, text, withdraws):
        require(withdraws and len(set(withdraws))==len(withdraws), 'Invalid withdrawal')
        affected = self.affected(withdraws)
        self.add(key,text)
        self.retired.update(withdraws)
        for k in withdraws:
            self.active.pop(k,None)
        self.stale.update(affected)
        return sorted(affected)

    def live(self):
        return set(range(1,len(self.steps)+1))-self.stale

    def record(self, step):
        require(step['id']==len(self.steps)+1, 'Assessment ID out of order')
        require(all(len(set(step[k]))==len(step[k]) for k in ('refs','uses')), 'Duplicate reference')
        require(set(step['refs'])<=self.active.keys(), 'Cite active exhibits only')
        require(step['refs'] or step['uses'], 'Cite evidence or a supported finding')
        require(set(step['uses'])<=self.live(), 'A required finding needs reassessment')
        require(not step['parent'] or step['parent'] in self.live(), 'Lead must be current')
        old = step['replaces']
        superseded = set()
        if old:
            require(1<=old<=len(self.steps) and self.steps[old-1]['q']==step['q'], 'Revisit the same test or open a new one')
            require(not any(s['replaces']==old for s in self.steps), 'Already revisited')
            if old in self.live():
                superseded = self.affected(findings=[old])
                require(not superseded.intersection(step['uses']), 'Circular revision')
        self.stale.update(superseded)
        self.steps.append(step)
        return sorted(superseded)

    def report(self, ids):
        require(ids and set(ids)<=self.live(), 'Report only current findings. Reassess or omit stale findings.')
        require(closure(self.steps,ids)<=self.live(), 'Stale proof')
        return {i:sorted({k for j in closure(self.steps,[i]) for k in self.steps[j-1]['refs']}) for i in ids}
