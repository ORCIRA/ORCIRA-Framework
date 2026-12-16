"""Write-once records, blinded completeness check, then authors supply keys."""
from launch import *
from draft import drafts
from supplement import supplements
from keycheck import combine

def pristine(root):
    require(all(not (root/k/'keys.txt').exists() for k in LETTERS),'early keys')

def unkeyed(root,issue=False):
    ids=brief(root,False)
    if issue:pristine(root)
    all_rows={};skip={}
    for letter in LETTERS:
        d=root/letter
        rows,reasons=drafts(d)
        all_rows.update({ids[k]:p for k,p in rows.items()})
        skip.update({ids[k]:v for k,v in reasons.items()})
    require(len(all_rows)+len(skip)==len(ids)==100,'cohort')
    lock(root/'drafts.json',all_rows,issue)
    lock(root/'withdrawn.json',skip,issue)
    a=alerts(root)
    fixed,_=freeze(root)
    additions={}
    for lane,items in roster(all_rows,'L'):
        folder=root/lane;allowed={};prompts=[]
        for k in items:
            row=all_rows[k];allowed[k]=list(row['sources'])
            lines=[opening(k,a[k]),'Opening scope',*fixed[k]['issues'],'Original records']
            lines.extend(i+' ['+v['label']+'] '+v['text'] for i,v in row['sources'].items())
            lines.extend(['Proposed later scope',*(row['add'] or ['None'])])
            prompts.append('\n'.join(lines))
        send(folder,{'prompts.txt':'\n\n'.join(prompts)+'\n',**{f:(STUDY/f).read_text() for f in ['COMPLETENESS.md','supplement.py']}},issue)
        lock(folder/'allowed.json',allowed,issue)
        if not issue:additions.update(supplements(folder))
    if not issue:require(additions.keys()==all_rows.keys(),'missing second scope')
    return all_rows,additions

def keyed(root,issue=False):
    if issue:pristine(root)
    a=alerts(root)
    fixed,w=freeze(root)
    records,additions=unkeyed(root)
    lock(root/'supplements.json',additions,issue)
    all_items={}
    for k,row in records.items():
        items=[['a',v] for v in fixed[k]['issues']]+[['e',v] for v in row['add']]+[['e',v['text']] for v in additions[k]['extra']]
        require(len({text for _,text in items})==len(items),'duplicate supplement')
        all_items[k]=dict(row=a[k],items=items)
    lock(root/'scope-extended.json',all_items,issue)
    for letter in LETTERS:
        part=dict(sorted((a[k].split('|')[1],v) for k,v in all_items.items() if a[k].split('|')[1].startswith(letter)))
        text='\n\n'.join(code+'\n'+'\n'.join(str(i)+' '+q for i,(_,q) in enumerate(v['items'],1)) for code,v in part.items())
        folder=root/letter
        send(folder,{'keyed.txt':text+'\n','schema.py':(BASE/'schema.py').read_text(),
                     **{f:(STUDY/f).read_text() for f in ('KEYS.md','keycheck.py')}},issue)
        lock(folder/'keyed.json',part,issue)
    return all_items,records,additions

def authored(root,issue=False):
    expected,records,extras=keyed(root)
    ids={v['row'].split('|')[1]:k for k,v in expected.items()}
    result={}
    for letter in LETTERS:
        d=root/letter
        cases,raw=combine(d)
        send(d,{'cases.txt':raw},issue)
        for p in cases:
            k=ids[p['code']]
            require([['a' if v['opening']=='a' else 'e',v['text']] for v in p['claims']]==expected[k]['items'],'key scope')
            require(all(records[k][t]==p[t] for t in ('sources','updates')),'changed sources')
            result[k]=p
    require(result.keys()==expected.keys(),'missing case')
    lock(root/'proposals.json',result,issue)
    return result

if __name__=='__main__':
    os.umask(0o077)
    d=Path(sys.argv[2])
    if sys.argv[1]=='records':
        v,_=unkeyed(d,True)
        print(len(v),'complete',sum(len(p['sources']) for p in v.values()),'original records',sum(len(p['add']) for p in v.values()),'later issues')
    elif sys.argv[1]=='keys':
        items,records,extra=keyed(d,True)
        print('review',Counter(x['status'] for x in extra.values()),sum(len(x['extra']) for x in extra.values()),'added',sum(len(x['items']) for x in items.values()),'total')
