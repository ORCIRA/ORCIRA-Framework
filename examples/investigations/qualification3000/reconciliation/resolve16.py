from core16 import *
import judge_check

def same(rows):
    return len({r['answer'] for r in rows})==1

def overlap(rows):
    return set.intersection(*(set(r['sources']) for r in rows)) if same(rows) else set()

def contested(rows):
    return rows[0]['answer']=='u' or not same(rows) or len({tuple(sorted(r['sources'])) for r in rows})>1 or not overlap(rows)

def proposals(rows):
    proposals=set()
    for v in rows:
        if v['answer']=='u' and 'gap' not in v:continue
        for cited in v['sources'] or ['-']:
            proposals.add((v['answer'],cited,v.get('gap',''),v.get('reopen','')))
    return proposals

def referrals(first,a,b):
    outcome={}
    for key,ref in truth(first).items():
        rows=ref,a[key],b[key]
        if contested(rows):outcome[key]=proposals(rows)
    return outcome

def review(root,first,issue=False):
    a,b=capture(root,first,issue)
    queue=referrals(first,a,b)
    rooms={}
    for letter in 'JK':
        for lane,parts in allocation(first,letter,n=5).items():
            lines=[];sizes=[];links={}
            for k,i in sorted(parts,key=lambda pair:rank(lane,pair)):
                p=first[k]
                ids=[e for e in queue if e[:2]==(k,i)]
                if not ids:continue
                labels=alias(lane,k,i,p)
                display={v:t for t,v in labels.items()}
                lines.append(heading(p,i,rank('display',lane,k,i)[:12],labels))
                for item in sorted(ids,key=lambda key:rank('ruling',lane,key)):
                    code=rank('choice',lane,item)[:12]
                    options=sorted(queue[item],key=lambda z:rank('review',lane,item,z))
                    lines.append('Test '+code+' / '+p['claims'][item[2]]['text'])
                    for j,(val,s,gap,condition) in enumerate(options,1):
                        cite=remap(s,display) if s!='-' else '-'
                        note=' / '+gap+' / '+condition if val=='u' else ''
                        lines.append(str(j)+'. '+val+':'+cite+note)
                    need(code not in links and options,'duplicate or empty')
                    links[code]=item,options
                    sizes.append((code,[o[0] for o in options]))
                lines.append('')
            need(links,'empty panel')
            for name,value in [('JUDGE.md',(HERE/'JUDGE.md').read_bytes()),('check.py',(HERE/'judge_check.py').read_bytes()),
                    ('evidence.txt','\n'.join(lines)+'\n'),('sizes.json',encoded(sizes))]:
                put(root,lane,name,value,issue)
            rooms[lane]=links
    return rooms

def decisions(root,first,issue=False):
    readers=capture(root,first)
    labels=truth(first)
    queue=referrals(first,*readers)
    rooms=review(root,first)
    groups={'J':{},'K':{}}
    pins={}
    for lane,slots in rooms.items():
        ratings=judge_check.parse(root/lane)
        need(list(ratings)==list(slots),'submission changed')
        group=groups[lane[0]]
        for code,chosen in ratings.items():
            tag,options=slots[code]
            need(tag not in group,'repeated ruling')
            group[tag]={options[i] for i in chosen}
        pins[lane]=digest((root/lane/'decisions.txt').read_bytes())
    store(root/'judgments.json',encoded(pins),issue)
    left,right=groups.values()
    need(left.keys()==right.keys()==queue.keys(),'incomplete review')
    return readers,labels,queue,left,right

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[2:])
    first=keys(prev,args)
    if sys.argv[1]=='send':print({k:len(v) for k,v in review(root,first,True).items()})
    elif sys.argv[1]=='collect':print(len(decisions(root,first,True)[2]))
