"""Independent reading batches with a balanced source-to-reader rotation."""
from prepare import check,inp,read,write,here,graph
from pathlib import Path
from hashlib import sha256
import sys
ROLES='JSA'
def token(prefix):return sha256(('handoff-blind-5149/'+prefix).encode()).hexdigest()[:10]
def load():
    check(inp);check(here/'observations')
    q={v['id'].split(':')[-1]:v['prompt'] for v in read(graph)['questions']}
    keys={p['id']:[t['claim'] for t in p['facts']] for p in read(inp/'key.json')}
    cases=read(inp/'evidence.json')
    result={}
    for r in ROLES:
        for k in [1,2]:
            group=read(here/'observations'/f'{r}{k}.json')
            assert sorted(x['id'] for x in group)==[p['id'] for p in cases[k-1::2]]
            for run in group:
                cid=run['id']
                result[cid,r]=dict(token=token(cid+r),caseId=cid,record={f:run[f] for f in ['id','steps','findings','handoff','stuck'] if f in run},
                    prompts={s['q']:q.get(s['q'],'Unrecognized question') for s in run['steps']},questions=keys[cid])
    assert len(result)==18
    return result
def assignments():
    # Same set of six cases once per reader. Relative to each source,
    # rotate reader order, report authorship and packet position.
    for i,r in enumerate(ROLES):
        for k in range(3):
            codes=[(f'D{j+1:02}',ROLES[(j+k+i)%3]) for j in range(6)]
            shift=(k*2+i)%6
            yield r+str(k+1),codes[shift:]+codes[:shift]
def dispatch(out):
    sources=load();check(inp,'reading.sha256')
    roles=read(inp/'reader_roles.json')
    for r,codes in assignments():
        d=out/'readers'/r
        write(d/'handoffs.json',[sources[c] for c in codes])
        (d/'task.txt').write_text(roles[r[0]]+'\n'+(inp/'read1.txt').read_text())
    for i in range(1,7):
        batch=[sources[f'D{i:02}',r] for r in ROLES]
        write(out/'reference'/f'{i}.json',sorted(batch,key=lambda x:x['token']))
    (out/'reference/task.txt').write_text((inp/'reference.txt').read_text())
def release(out):
    check(here/'results/phase1')
    for r,codes in assignments():
        casefile=out/'readers'/r/'handoffs.json'
        assert [x['token'] for x in read(casefile)]==[token(cid+s) for cid,s in codes]
        assert sorted(x['token'] for x in read(here/'results/phase1'/f'{r}.json'))==sorted(token(cid+s) for cid,s in codes)
    write(out/'sources.json',read(inp/'evidence.json'))
    (out/'verify.txt').write_text((inp/'read2.txt').read_text())
if __name__=='__main__':
    (release if '--release' in sys.argv else dispatch)(Path(sys.argv[1]))
