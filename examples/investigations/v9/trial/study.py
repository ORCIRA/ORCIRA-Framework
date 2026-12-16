"""Rebuild the blinded grading packets and check compact visits and answer paths."""
from pathlib import Path
import json,csv,sys
from hashlib import sha256
from collections import Counter
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from author import build,baseline,short,triple,family
PILOT='fcb49f0dc8ed1f93893383e04610a406534965457e4baf2a8c9535230e1fe321'
FINAL='d1a4a9c456cf8d101e1acef856345e8eaac430d5668b54c5c4bcc29986766372'
def read(p):return json.loads(p.read_bytes())
def check(p):
    for line in (p/'SHA256SUMS').read_text().splitlines():
        h,k=line.split('  ',1)
        assert sha256((p/k).read_bytes()).hexdigest()==h
def study(folder,prepare):
    folder.mkdir(parents=True,exist_ok=True)
    for p in [d,d/'submissions',d/'retest']:check(p)
    if not prepare:check(d/'coding')
    graphs={'8.1':baseline(),'pilot':build(True),'9':build()}
    for k,h in [('pilot',PILOT),('9',FINAL)]:
        assert sha256((json.dumps(graphs[k],ensure_ascii=False,separators=(',',':'))+'\n').encode()).hexdigest()==h
    records=[]; decisions=[]
    for i,(packet,key) in enumerate(zip(read(d/'packets.json'),read(d/'key.json'),strict=True),1):
        batch=[]
        for arm,idx in [('8.1',i+4*(i%2)),('pilot',i+4*(1-i%2)),('9',i)]:
            g=graphs[arm]
            if prepare:
                # Reconstruct the exact pilot bytes even after the candidate changes.
                dest=folder/'assignments'/('round2' if arm=='9' else 'trial')/f'R{idx}'
                dest.mkdir(parents=True,exist_ok=True)
                body=(d.parent.parent/'v8r1/shared/core.definition.json').read_bytes() if arm=='8.1' else (
                    json.dumps(g,ensure_ascii=False,separators=(',',':'))+'\n').encode()
                (dest/'graph.json').write_bytes(body)
                (dest/'packet.json').write_text(json.dumps(packet,ensure_ascii=False,indent=2))
                (dest/'task.txt').write_bytes((d/'task.txt').read_bytes())
            raw=read(d/('retest' if arm=='9' else 'submissions')/f'R{idx}.json')
            tok=sha256(('soc9/'+arm+str(i)).encode()).hexdigest()[:9]
            qs={short(q['id']):q for q in g['questions']}
            defs={s['q']:{k:qs[s['q']][k] for k in ['prompt','assessmentCriteria']} for s in raw['steps']}
            batch.append(dict(token=tok,record=raw,definitions=defs))
            records.append((i,packet,key,arm,tok,raw))
        if prepare:
            (folder/f'panel{i}.json').write_text(json.dumps(dict(packet=packet,submissions=sorted(batch,key=lambda r:r['token'])),ensure_ascii=False,indent=2))
    if prepare:
        (folder/'task.txt').write_bytes((d/'judge.txt').read_bytes())
        return
    for i,packet,key,arm,tok,raw in records:
        g=graphs[arm]
        coder=next(row for row in read(d/'coding'/f'panel{i}.json') if row['token']==tok)
        assert len(coder['grades'])==5 and set(coder['grades'])<={'direct','absent','partial','wrong'}
        qs={short(q['id']):q for q in g['questions']}
        entries={short(q) for q in g['entryQuestionIds']}
        edges={triple(e):e for e in g['transitions']}
        ids={f'E{j+1}' for j in range(len(packet['exhibits']))}
        def refs(s):return bool(s['refs']) and set(s['refs'])<=ids and len(set(s['refs']))==len(s['refs'])
        steps=raw['steps'];valid=[False];claims=[set()]
        assert raw['id']==packet['id']
        for n,s in enumerate(steps,1):
            k=s['q'];p=s['from'];deps=s['deps']
            ok=refs(s) and s['a'] in ('yes','no','unknown') and s['claim'].strip() and s['why'].strip()
            ok=ok and all(0<j<n and valid[j] for j in deps) and len(set(deps))==len(deps)
            if s['a']=='unknown':ok=ok and bool(s.get('gap','').strip() and s.get('reopen','').strip())
            if p:
                prev=steps[p-1]
                edge=edges.get((prev['q'],prev['a'],k))
                ok=ok and 0<p<n and valid[p] and edge is not None
                if edge and (proof:=edge['metadata'].get('requiresIndependentMatch')):
                    ok=ok and any(steps[j-1]['a']=='yes' and steps[j-1]['q']==short(proof) for j in deps)
            else:
                ok=ok and k in entries
                for role in qs[k]['metadata'].get('resumePrerequisites',[]):
                    types={'matching-record':['primary-match','independent-match','restored-event-match'],
                           'validated-event':['primary-validation','independent-validation','restored-provenance','restored-corroboration']}[role]
                    ok=ok and any(steps[j-1]['a']=='yes' and family(qs[steps[j-1]['q']]) in types and
                        qs[steps[j-1]['q']]['metadata']['domain']==qs[k]['metadata']['domain'] for j in deps)
            valid.append(bool(ok))
            claims.append(set(s['refs']).union(*(claims[j] for j in [p,*deps] if 0<=j<n)))
        for j,(answer,expected,grade) in enumerate(zip(raw['answers'],key,coder['grades'],strict=True),1):
            via=answer['via']
            supported=bool(via) and all(0<x<len(valid) and valid[x] for x in via)
            accurate=answer['a']==expected[0]
            cited=refs(answer) and set(expected[1:])<=set(answer['refs'])
            covered=supported and set(answer['refs'])<=set().union(*(claims[x] for x in via))
            decisions.append(dict(arm=arm,id=packet['id'],token=tok,number=j,claim=packet['tests'][j-1],answer=answer['a'],expected=expected[0],
                via=' '.join(map(str,via)),refs=' '.join(answer['refs']),correct=accurate,cited=cited,validPath=supported,covered=covered,
                grade=grade,passed=accurate and cited and covered and grade=='direct',visits=len(steps),validVisits=sum(valid),note=coder['note']))
    stats={}
    for arm in graphs:
        rows=[r for r in decisions if r['arm']==arm]
        assert len(rows)==20
        stats[arm]={k:sum(r[k] for r in rows) for k in ['correct','cited','validPath','covered','passed']}
        stats[arm].update({k:sum(r[k] for r in rows if r['number']==1) for k in ['visits','validVisits']})
        stats[arm]['judgments']=dict(Counter(r['grade'] for r in rows))
    print(stats)
    with (folder/'trial.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(decisions[0]),lineterminator='\n')
        w.writeheader();w.writerows(decisions)
    (folder/'trial.json').write_text(json.dumps(stats,indent=2)+'\n')
if __name__=='__main__':study(Path(sys.argv[1]),'--prepare' in sys.argv)
