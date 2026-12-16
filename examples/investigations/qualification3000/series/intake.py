"""Series intake. Reuse the sealed evidence and key readers. Never change a published packet."""
import sys,os,json
from pathlib import Path
BASE=Path(__file__).resolve().parent
M=BASE.parent/'evidence'
sys.path.insert(0,str(M))
import material as m
from assemble import conflicts,resolution
from replacements import more
from material import validate,load,save,blind,produce,compare,digest
def stage(root):return int(root.name.rsplit('-',1)[1])
def loc(root):
    n=stage(root)
    assert n%25==0 and 150<=n<=500
    return (BASE/str(n),root.parent/('core-evidence' if n==150 else 'core-'+str(n-25)))
def history(root):
    dest,prev=loc(root)
    if stage(root)==150:
        names=['earlier.txt','candidates.txt','fg.txt','hij.txt']
    else:names=['history.txt','current.txt']
    save(root/'Screen/history.txt',''.join((prev/'Screen'/p).read_text()for p in names))
def screen(root,parts):
    history(root)
    assert len(parts)>=5 and parts=='ABCDEFGHIJKLMNOPQRSTUVWXYZ'[:len(parts)]
    more(root,parts,'current.txt')
    return parts
def origins(root,parts):
    screen(root,parts)
    codes={a+str(i) for a in parts for i in range(1,6)}
    labels={}
    for line in (root/'Screen/decisions.txt').read_text().splitlines():
        tag,verdict,note=map(str.strip,line.split('|'))
        assert tag in codes and verdict in ('accept','hold') and note,line
        codes.remove(tag);labels[tag]=verdict
    assert not codes,codes
    return labels

def assemble(root,parts):
    allowed=origins(root,parts)
    votes=resolution(root,parts)
    candidates={};held={};readers={}
    for a in parts:
        blind(root,a)
        verdicts,issues=compare(root,a)
        readers.update(verdicts)
        for i,p in enumerate(produce(root,a),1):
            code=a+str(i)
            if allowed[code]!='accept':
                held[code]='causal overlap or uncertainty';continue
            for j,q in enumerate(p['claims'],1):
                tag=code+str(j);when,ans,note=verdicts[tag]
                for z,key in enumerate(q['key']):
                    if (tag,z) in issues:
                        call=votes[tag,z]
                        other,refs=ans[z].split(':')
                        if when=='x' or call=='x' or call not in (key['answer'],other):held[code]='dispute'
                        elif key['answer']!=call:key.update(answer=other,sources=list(refs.upper()))
            if code in held:continue
            try:validate(p,i==1)
            except AssertionError:held[code]='correction condition after adjudication';continue
            for j,q in enumerate(p['claims'],1):
                when=verdicts[code+str(j)][0]
                author='a' if q['trigger']=='alert'else 'e'
                q.update(author=author,reader=when,opening='a' if when==author=='a' else 'e')
            if not any(q['opening']=='a'for q in p['claims']):held[code]='timing';continue
            candidates[code]=dict(p,code=code)
    slots=[a+str(i)for a in 'ABCDE' for i in range(1,6)]
    chosen={k:k for k in slots if k in candidates};pool=sorted(set(candidates)-set(slots))
    for k in slots:
        if k in chosen:continue
        sub=next((a for a in pool if (a[1]=='1')==(k[1]=='1')),None)
        if sub:chosen[k]=sub;pool.remove(sub)
    assert len(chosen)==25,(set(slots)-set(chosen),pool,held)
    packets=[candidates[chosen[k]]for k in slots]
    assert len({p['org'].casefold()for p in packets})==len({p['mechanism'].casefold()for p in packets})==25
    assert len({v['text'] for p in packets for v in p['sources'].values()})==100
    save(root/'selection.json',dict(slots=chosen,held=held,unassigned=pool))
    save(root/'packets.json',packets);save(root/'independent.json',readers)
    return packets,readers

if __name__=='__main__':
    os.umask(0o077)
    root=Path(sys.argv[1]);op=sys.argv[2];parts=sys.argv[3] if len(sys.argv)>3 else 'ABCDEFGH'
    if op=='blind':
        for a in parts:blind(root,a)
    if op=='screen':screen(root,parts)
    if op=='conflicts':print('material disputes',len(conflicts(root,parts)))
    if op=='assemble':print('selected',len(assemble(root,parts)[0]))
    if op=='status':
        for a in parts:
            if (root/f'Blind{a}/calls.txt').exists():print(a,compare(root,a)[1])
            elif (root/f'Author{a}/proposals.json').exists():print(a,'proposals')
