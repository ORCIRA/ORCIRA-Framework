"""Link material misses to masked plan pursuit without inventing omitted claims."""
from session import *
from collections import Counter,defaultdict
def tally(root):
    cases=load(root/'packets.json')
    scored=load(root/'scored.json')['checks']
    evidence={}
    for b in BLOCKS:
        labels=load(root/f'aliases{b}.json')
        marks=(root/f'Assess{b}/marks.txt').read_text().splitlines()
        for row in marks:
            token,digits,note=[s.strip() for s in row.split('|')]
            n,a,t,targets=labels[token]
            for j,digit in zip(targets,digits,strict=True):evidence[str(n),a,t,j]=int(digit)
    sums=defaultdict(Counter);events=defaultdict(set)
    for number,group in scored['grades'].items():
        p=cases[int(number)-326]
        for a,marks in group.items():
            c=sums[a]
            for i,grade in enumerate(marks):
                for j,q in enumerate(p['claims']):
                    target=q['key'][i]['answer']
                    value=grade[2][j]
                    phase='original' if not i else 'correction'
                    c[phase+'_due_'+target]+=1
                    if value==target.upper():
                        c[phase+'_supported_'+target]+=1
                        continue
                    events[a].add(number);c[phase+'_miss_'+target]+=1
                    if value=='-':c['omission']+=1
                    if i:continue
                    if q['opening']=='a':
                        c['early_miss']+=1
                        c['planned_locked']+=int(grade[1][j])
                        if a in ('11','15','N'):c['planned_wording']+=evidence[number,a,1,j]
                    else:c['later_or_disputed_miss']+=1
    for a in ARMS:sums[a]['events_with_misses']=len(events[a])
    save(HERE/'data/misses.json',sums)
    for a in ['11','15','N']:print(a,dict(sums[a]))
if __name__=='__main__':tally(Path(sys.argv[1]))
