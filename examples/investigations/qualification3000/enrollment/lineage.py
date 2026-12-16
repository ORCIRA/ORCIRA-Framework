"""Compare confidential trial packets against the earlier research panels.
Only evidence text and prompts enter the reviewer views. No answer keys.
"""
import itertools,sys,os,unicodedata,re,shutil
from pathlib import Path
from collections import Counter,defaultdict
from intake import HERE,read,digest,store,commit,audit_input
from check import need
from lineage_reader import validate

def legacy():
    base=HERE.parents[1]
    items=[]
    pins={}
    def load(file):
        pins[str(file.relative_to(base.parents[1]))]=digest(file)
        return read(file)
    def add(name,summary,extra=()):
        items.append(dict(name=name,summary=summary,records=list(extra)))
    for subject in ['mail','identity','endpoint','cloud','services']:
        for x in load(base.parents[1]/'review/core-investigations'/(subject+'.json')):
            add('first20',x['title']+'. '+x['trigger'],[x['scope']])
    for x in load(base/'v5/level2/cases.json'):
        add('second100',x['title']+'. '+x['question'],[s[3] for s in x['steps']])
    for f in ['packets','cyber','holdout']:
        for x in load(base/'blind/trial'/(f+'.json')):
            add('blind',x['title']+'. '+x['claims'][0],x['evidence'].values())
    for v in ['v6','v7','v8','handoff81']:
        folder=base/v/('inputs' if v=='handoff81' else 'trial/inputs')
        for x in load(folder/'evidence.json'):
            facts=[e['text'] for e in x['exhibits']]
            add(v,facts[0],facts)
    for v in ['progressive10','v11/trial']:
        folder=base/v/'cases'
        for f in sorted(folder.glob('P*.json')):
            x=load(f)
            src=x['sources']
            facts=[e['text'] for e in (src.values() if isinstance(src,dict) else src)]
            add(v,x['alert'],facts+([x['update']] if 'update' in x else [e['text'] for e in x['corrections']]))
    need(len(items)==187,'prior inventory changed')
    return {'L%03d'%(i+1):v for i,v in enumerate(items)},pins

def normalize(s):
    return ' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',s).casefold()))

def terms(s):
    return ['#' if any(c.isdigit() for c in k) else k for k in normalize(s).split()]

def features(row):
    grams,words=set(),set()
    for text in [row['summary'],*row['records']]:
        tokens=terms(text)
        grams.update(zip(tokens,tokens[1:],tokens[2:],tokens[3:]))
        words.update(t for t in tokens if len(t)>3)
    return dict(grams=grams,words=words,records={normalize(v) for v in row['records'] if v},alert=normalize(row['alert']) if 'alert' in row else None)

def shape(p):
    # Canonicalize all source letters by their role in the key. No answers shown to reviewers.
    letters=list(p['sources'])+['U','V']
    patterns={}
    for s in letters:
        change=next((v['id'] for v in p['updates'] if s==v['withdraws']),s if s in 'UV' else '')
        kind='correction' if s in 'UV' else 'original'
        uses=[[sum(s in support for support in r['sources']) for r in q['key']] for q in p['claims']]
        patterns[s]=[kind,change,sorted(uses)]
    verdicts=sorted(''.join(v['answer'] for v in q['key']) for q in p['claims'])
    return commit([sorted(patterns.values()),verdicts])

def similarity(a,b):
    def j(k):
        return len(a[k]&b[k])/max(1,len(a[k]|b[k]))
    common=len(a['grams']&b['grams'])
    return dict(words=round(j('words'),5),phrases=common,gram_ratio=round(j('grams'),5),
                same_record=bool(a['records']&b['records']),same_alert=a['alert']==b['alert'])

def frame(sealed):
    proposals=audit_input(sealed)
    old,pins=legacy()
    new={}
    for k,p in proposals.items():
        summary=f"{p['org']} / {p['mechanism']} / {p['alert']}"
        new[k]=dict(name='incoming',summary=summary,alert=p['alert'],
                    records=[v['text'] for v in p['sources'].values()]+[v['text'] for v in p['updates']])
    rows={**new,**old}
    fv={k:features(r) for k,r in rows.items()}
    signatures={k:shape(p) for k,p in proposals.items()}
    pairs=[]
    for i,j in itertools.chain(itertools.combinations(new,2),itertools.product(new,old)):
        row=similarity(fv[i],fv[j])
        prior=j in old
        same=lambda key:not prior and normalize(proposals[i][key])==normalize(proposals[j][key])
        row.update(left=i,right=j,prior=prior,same_org=same('org'),same_mechanism=same('mechanism'),
                   same_shape=not prior and signatures[i]==signatures[j])
        row['hold']=any(v for k,v in row.items() if k.startswith('same_'))
        row['cue']=row['hold'] or row['phrases']>0 or row['words']>=0.24
        pairs.append(row)
    return rows,pins,pairs

def packet(rows,pairs,lane):
    ranking=defaultdict(list)
    for p in pairs:
        for a,b in [('left','right'),('right','left')]:
            if p[a].startswith('R'):
                ranking[p[a]].append((p['same_record'],p['phrases'],p['words'],p[b]))
    output=[]
    for k in sorted(rows,key=lambda k:(k[0],commit([lane,k]))):
        r=rows[k]
        desc=' '.join(r['summary'].split())
        if k.startswith('R'):
            top=sorted(ranking[k],reverse=True)
            closest=[x[-1] for x in top[:2]]
            closest+= [x[-1] for x in top[2:] if x[0] or x[1]>0 or x[2]>=.24]
            desc+=' | compare '+','.join(closest)
        output.append(k+' '+desc)
    return '\n'.join(output)+'\n'

def prepare(work,sealed):
    rows,pins,pairs=frame(sealed)
    store(sealed/'legacy-pins.json',pins)
    store(sealed/'pairs.json',pairs)
    for lane in ['I1','I2']:
        folder=work/lane
        folder.mkdir(mode=0o700)
        for f in ['LINEAGE.md','CHECKER.md','check.py','lineage_reader.py']:
            shutil.copyfile(HERE/f,folder/f)
        (folder/'frame.txt').write_text(packet(rows,pairs,lane))
        store(folder/'evidence.json',rows)
    print('all pairs',len(pairs),'review cues',sum(r['cue'] for r in pairs),'automatic holds',sum(r['hold'] for r in pairs))

def seal(work,sealed):
    rows,pins,pairs=frame(sealed)
    need(pins==read(sealed/'legacy-pins.json') and pairs==read(sealed/'pairs.json'),'source drift')
    packets={}
    for lane in ['I1','I2']:
        folder=work/lane
        for f in ['LINEAGE.md','CHECKER.md','check.py','lineage_reader.py']:
            need(digest(HERE/f)==digest(folder/f),'lineage instructions changed')
        need((folder/'frame.txt').read_text()==packet(rows,pairs,lane) and read(folder/'evidence.json')==rows,'changed frame')
        decisions=validate(folder/'decisions.txt',rows)
        packets[lane]=dict(decisions=decisions,inputs={k:digest(folder/k) for k in ['frame.txt','evidence.json','decisions.txt']})
    store(sealed/'lineage-lock.json',packets)
    print('independence review',commit(packets))

if __name__=='__main__':
    os.umask(0o077)
    {'prepare':prepare,'seal':seal}[sys.argv[1]](*map(Path,sys.argv[2:]))
