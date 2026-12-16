"""Accept independently screened origins, resolve reference conflicts before opening."""
from material import *
from replacements import more
from copy import deepcopy
ALL=PARTS+'FGHIJ'
def origins(root):
    screen(root);more(root,'FG','fg.txt');more(root,'HIJ','hij.txt')
    labels={}
    for file,parts in [('screen.txt',PARTS),('fg-review.txt','FG'),('hij-review.txt','HIJ')]:
        codes={a+str(i)for a in parts for i in range(1,6)}
        for line in (root/'Screen'/file).read_text().splitlines():
            tag,decision,note=map(str.strip,line.split('|'))
            assert tag in codes and note and decision in ('accept','hold'),line
            codes.remove(tag);labels[tag]=decision
        assert not codes
    return labels
def conflicts(root,parts):
    pages=[];tags={}
    for a in parts:
        _,issues=compare(root,a)
        for (tag,i) in issues:
            p=produce(root,a)[int(tag[1])-1]
            j=int(tag[2])-1
            t=hashlib.sha256(f'independent{tag}-{i}'.encode()).hexdigest()[:12]
            tags[t]=(tag,i)
            live={k:v['label']+' / '+v['text']for k,v in p['sources'].items()}
            for u in p['updates'][:i]:del live[u['withdraws']];live[u['id']]=u['text']
            pages.append(t+' / '+p['day']+' '+p['interval']+' UTC / '+p['claims'][j]['text']+'\n'+'\n'.join(k+' '+v for k,v in live.items()))
    save(root/('Resolve'+parts)/'claims.txt','\n\n'.join(pages)+'\n')
    return tags
def resolution(root,parts):
    by=conflicts(root,parts);votes={}
    if by:
        for row in (root/('Resolve'+parts)/'calls.txt').read_text().splitlines():
            code,vote,note=map(str.strip,row.split('|'))
            assert code in by and vote in ('y','n','u','x') and note
            votes[by.pop(code)]=vote
    assert not by
    return votes
def assemble(root):
    allowed=origins(root)
    grades={};candidates={};reasons={}
    votes=resolution(root,ALL)
    for a in ALL:
        blind(root,a)
        verdicts,issues=compare(root,a)
        grades.update(verdicts)
        for i,p in enumerate(produce(root,a),1):
            code=a+str(i)
            if allowed[code]!='accept':
                reasons[code]='origin';continue
            for j,q in enumerate(p['claims'],1):
                tag=code+str(j);timing,answers,note=verdicts[tag]
                q.update(author='a' if q['trigger']=='alert' else 'e',reader=timing,
                    opening='a' if q['trigger']=='alert' and timing=='a' else 'e')
                for z,k in enumerate(q['key']):
                    if (tag,z) in issues:
                        new=votes[tag,z]
                        other,refs=answers[z].split(':')
                        if new=='x' or timing=='x' or new not in [k['answer'],other]:
                            reasons[code]='dispute'
                        elif new!=k['answer']:
                            k.update(answer=other,sources=list(refs.upper()))
            if not any(q['opening']=='a'for q in p['claims']):reasons[code]='timing'
            if code in reasons:continue
            validate(dict(p,claims=[{k:q[k] for k in ("text","reason","trigger","key")}for q in p["claims"]]),i==1)
            candidates[code]=dict(p,code=code)
    slots=[a+str(i)for a in PARTS for i in range(1,6)]
    chosen={c:c for c in slots if c in candidates}
    pool=sorted(set(candidates)-set(chosen))
    for same in [True,False]:
        for slot in slots:
            if slot in chosen:continue
            code=next((c for c in pool if (c[1]=='1')==(slot[1]=='1') and
                (not same or c[0]==dict(zip(PARTS,'JIHFG'))[slot[0]])),None)
            if code:chosen[slot]=code;pool.remove(code)
    assert len(chosen)==25,(set(slots)-set(chosen),pool,reasons)
    packets=[candidates[chosen[k]] for k in slots]
    assert len({x['org'].lower()for x in packets})==len({x['mechanism']for x in packets})==25
    assert len({v['text'] for p in packets for v in p['sources'].values()})==100
    save(root/'packets.json',packets);save(root/'independent.json',grades)
    save(root/'selection.json',dict(slots=chosen,unassigned=pool,held=reasons))
    return packets,grades
if __name__=='__main__':
    root=Path(sys.argv[1])
    if sys.argv[2]=='resolve':print('conflicts',len(conflicts(root,ALL)))
    else:print('ready',len(assemble(root)[0]))
