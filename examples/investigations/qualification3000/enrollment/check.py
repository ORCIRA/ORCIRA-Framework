"""Parse purpose-authored fictional packets, validate scope, time and versioned reference keys."""
from datetime import date, time
from pathlib import Path
import re,sys,json
from collections import Counter

def need(ok,why):
    if not ok:
        raise ValueError(why)

def verdict(item,live):
    a,s=item.split(':')
    need(a in ('y','n','u'),'bad answer')
    sets=s.split(',')
    need(all(k and set(k)<=live and len(k)==len(set(k)) for k in sets),'missing, repeated or inactive citation '+s)
    canon=sorted(''.join(sorted(k)) for k in sets)
    need(len(set(canon))==len(canon) and not any(set(a)<set(b) for a in canon for b in canon),'redundant citation choice')
    return {'answer':a,'sources':canon}

def parse(path):
    packets=[]
    for line,raw in enumerate(path.read_text().splitlines(),1):
        if not raw.strip():
            continue
        try:
            fields=[x.strip() for x in raw.split('|')]
            need(all(fields),'blank field')
            k,*args=fields
            if k=='@':
                code,org,mechanism,day,interval,alert=args
                need(re.fullmatch('[A-H](0[1-9]|1[0-5])',code),'code')
                need(date.fromisoformat(day)<date(2026,12,16),'use earlier date')
                start,end=interval.split('-')
                need(time.fromisoformat(start)<time.fromisoformat(end),'time order')
                p=dict(code=code,org=org,mechanism=mechanism,day=day,interval=interval,alert=alert,sources={},updates=[],claims=[])
                packets.append(p)
                live=set()
                stages=[]
            elif k in ('U','V'):
                old,text=args
                need(k==('U' if not p['updates'] else 'V') and len(p['updates'])<2 and old in p['sources'] and old in live,'update order or old source')
                stages.append(live.copy())
                live.remove(old)
                live.add(k)
                p['updates'].append(dict(id=k,withdraws=old,text=text))
            elif k=='?':
                opening,claim,*keys=args
                need(opening in ('a','e') and len(keys)==3 and len(stages)==2,'objective shape')
                p['claims'].append(dict(opening=opening,text=claim,key=[verdict(v,w) for v,w in zip(keys,[*stages,live])]))
            else:
                label,text=args
                need(not stages and len(live)<7 and k=='BCDEFGH'[len(live)],'source order')
                live.add(k)
                p['sources'][k]=dict(label=label,text=text)
        except Exception as exc:
            raise ValueError(f'line {line}: {exc}') from exc
    need(len(packets)==15,'need 15 cases')
    for i,p in enumerate(packets,1):
        code=p['code']
        def chk(ok,msg):
            need(ok,code+' '+msg)
        chk(code==packets[0]['code'][0]+f'{i:02}','wrong position')
        chk(len(p['sources'])>=4 and len(p['updates'])==2,'sources')
        chk(3<=len(p['claims'])<=6 and sum(q['opening']=='a' for q in p['claims'])>=2,'objective count')
        chk(len({q['text'] for q in p['claims']})==len(p['claims']),'duplicate objective')
        changed=same=0
        for idx,u in enumerate(p['updates']):
            hits=0
            for q in p['claims']:
                before,after=q['key'][idx:idx+2]
                uses=any(u['withdraws'] in s for s in before['sources'])
                new=any(u['id'] in s for s in after['sources'])
                if before['answer']!=after['answer']:
                    chk(uses or new,'changed verdict unrelated to correction')
                    changed+=1
                elif uses and new:
                    same+=1
                hits+=int(uses or new)
            chk(hits,u['id']+' has no effect')
        chk(changed and same,'need a changed answer and a retained answer requiring fresh proof')
    for k in ('org','mechanism','alert'):
        need(len({p[k].casefold() for p in packets})==len(packets),'repeated '+k)
    return packets

if __name__=='__main__':
    cases=parse(Path(sys.argv[1]))
    print('ok',len(cases),'cases',sum(len(x['claims']) for x in cases),'objectives',Counter(len(x['claims']) for x in cases))
