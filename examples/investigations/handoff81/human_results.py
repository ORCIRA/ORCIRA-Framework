"""Score offline returns in a new private folder. Never mix them into the AI observations."""
from pathlib import Path
import sys, json, re, math
from score import read, write, check, here, inp, graph, token, anchor, csvwrite, evidence_match

def require(ok,reason):
    if not ok: raise ValueError(reason)

def collect(workshop,returns,out):
    check(inp)
    check(here/'results/reference')
    roster=read(workshop/'facilitator.json')
    labels={r['label']:slot for slot,r in roster.items()}
    require(len(labels)==12,'Unexpected roster')
    cases={p['id']:p for p in read(inp/'evidence.json')}
    key={p['id']:p['facts'] for p in read(inp/'key.json')}
    coded={t['token']:t['answers'] for path in (here/'results/reference').glob('ref?.json') for t in read(path)}
    seen=set()
    timings=[];scores=[]
    require(returns.is_dir(),'A separate folder of completed reviewer JSON files is required')
    for p in sorted(returns.glob('*.json')):
        data=read(p)
        label=data['label']
        require(label in labels and label not in seen,'Unexpected or repeated participant')
        seen.add(label)
        slot=labels[label]
        session=roster[slot]
        require(data['protocol']=='orcira-handoff-review-1' and data['version']==read(graph)['version'],'Unknown format or Core')
        require(data['complete'] is True and len(data['results'])==len(session['reads'])==3,'Incomplete submission')
        html=(workshop/session['files'][1]).read_text()
        tasks=json.loads(re.search(r'id="bundle">(.*?)</script>',html,re.S)[1])['tasks']
        for meta,task,row in zip(session['reads'],tasks,data['results'],strict=True):
            cid=meta['caseId']
            require(row['caseId']==task['caseId']==cid!=session['author'] and row['token']==meta['token']==task['token'],'Unexpected case or order')
            ids={e['id'] for e in cases[cid]['exhibits']}
            require(task['exhibits']==cases[cid]['exhibits'] and task['questions']==[f['claim'] for f in key[cid]],'Changed task')
            human_source=session['mode']=='mixed' and meta['source']!='A'
            ref=coded[token(cid+meta['source'])] if not human_source else None
            base=dict(label=label,reader=slot[0],caseId=cid,author=meta['source'],source='human' if human_source else 'AI')
            one=row['reconstruction'];two=row['verification']
            for name,stage in [('reconstruct',one),('verify',two)]:
                seconds=stage['activeSeconds']
                require(type(seconds) in (int,float) and math.isfinite(seconds) and seconds>0,'Invalid duration')
                require(type(stage['ease'])==int and 1<=stage['ease']<=5 and (stage['confidence'] is None or type(stage['confidence'])==int and 1<=stage['confidence']<=5),'Invalid rating')
                require(len(stage['answers'])==3 and all(type(stage[k])==int and stage[k]>=0 for k in ['exhibitOpens','stepJumps','findingJumps']),'Incomplete measures')
                timings.append(dict(**base,phase=name,**{k:stage[k] for k in ['activeSeconds','exhibitOpens','stepJumps','findingJumps','ease','confidence']}))
            require(one['exhibitOpens']==0,'Exhibits available during reconstruction')
            n=one['unresolvedStep']
            require((n is None and not one['reopen']) or (type(n)==int and 1<=n<=len(task['record']['steps']) and one['reopen'].strip()),'Invalid reopening reference')
            for i,(a,b,fact) in enumerate(zip(one['answers'],two['answers'],key[cid],strict=True)):
                require((a['a']=='unstated' and a['loc']=='-') or (a['a'] in ['yes','no','unknown'] and anchor(task['record'],a['loc'])),'Invalid reconstruction answer')
                require(b['a'] in ['yes','no','unknown'] and b['action'] in ['agree','correct','add'],'Invalid verification answer')
                require(b['refs'] and len(set(b['refs']))==len(b['refs']) and set(b['refs'])<=ids,'Invalid exhibits')
                expected='add' if a['a']=='unstated' else ('agree' if b['a']==a['a'] else 'correct')
                scores.append(dict(**base,number=i+1,first=a['a'],loc=a['loc'],fidelity=ref[i]['a']==a['a'] if ref else 'pending independent coding',
                    initial=a['a']==fact['a'],second=b['a'],cited=' '.join(b['refs']),correct=b['a']==fact['a'],
                    verified=evidence_match(b,fact,ids),action=b['action'],consistent=b['action']==expected,openedAny=two['exhibitOpens']>0))
    require(seen,'No complete responses')
    out.mkdir(exist_ok=False,parents=True)
    csvwrite(out/'reviews.csv',scores)
    csvwrite(out/'effort.csv',timings)
    write(out/'counts.json',dict(returned=len(seen),absent=sorted(set(labels)-seen),readings=len(scores)//3,answers=len(scores)))
    print(len(seen),'returns,',len(scores)//3,'readings. Inspect source coding, reopening text and attestations independently.')
if __name__=='__main__':
    collect(*(Path(p) for p in sys.argv[1:]))
