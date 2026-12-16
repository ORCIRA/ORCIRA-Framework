from pathlib import Path
import json

def need(v,msg):
    if not v:raise ValueError(msg)

def drafts(d):
    fixed=json.loads((d/'fixed.json').read_bytes())
    skip={}
    for row in (d/'skipped.txt').read_text().splitlines():
        if not row.strip():continue
        k,why=row.split('|')
        need(k in fixed and k not in skip and len(why)>10,'withdrawal')
        skip[k]=why
    result={}
    for row in (d/'records.txt').read_text().splitlines():
        if not row.strip():continue
        parts=[v.strip() for v in row.split('|')]
        need(all(parts),'empty field')
        tag,*values=parts
        if tag=='@':
            k,=values
            need(k in fixed and k not in skip and k not in result,'header')
            result[k]=dict(sources={},updates=[],add=[])
            a=result[k]
            continue
        need(result,'header missing')
        sources,updates,add=a.values()
        if tag in ('U','V'):
            old,text=values
            need(len(sources)>=4 and len(updates)<2 and tag=='UV'[len(updates)] and old in sources and
                 old not in [v['withdraws'] for v in updates] and text!=sources[old]['text'],'correction '+k)
            updates.append(dict(id=tag,withdraws=old,text=text))
        elif tag=='+':
            q,=values
            need(len(updates)==2 and len(q)>8 and q not in add+fixed[k]['issues'],'late issue '+k)
            add.append(q)
        else:
            label,text=values
            need(not updates and len(sources)<7 and tag=='BCDEFGH'[len(sources)],'exhibits '+k)
            sources[tag]=dict(label=label,text=text)
    need(list(result)==[k for k in fixed if k not in skip],'packet order')
    for k,p in result.items():
        need(len(p['updates'])==2 and len(fixed[k]['issues'])+len(p['add'])>=3,'incomplete '+k)
    return result,skip
if __name__=='__main__':
    values,skip=drafts(Path.cwd())
    print('events',len(values),'withdrawn',len(skip),'records',sum(len(x['sources']) for x in values.values()),
          'additional questions',sum(len(x['add']) for x in values.values()))
