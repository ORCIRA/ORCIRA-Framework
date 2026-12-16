from scope_stage import *
from packet_adapter import packets
from align import matching

def map_view(a,independent,fixed,ids):
    result=[]
    sizes={}
    for k in ids:
        lines=[opening(k,a[k])]
        lines.extend(f'Question {i} {v}' for i,v in enumerate(independent[k],1))
        lines.extend(f'Issue {i} {v}' for i,v in enumerate(fixed[k]['issues'],1))
        result.append('\n'.join(lines))
        sizes[k]=[len(independent[k]),len(fixed[k]['issues'])]
    return '\n\n'.join(result)+'\n',sizes

def mapper_inputs(root,issue=False):
    a=alerts(root)
    fixed,w=freeze(root)
    for role in 'MN':
        for lane,ids in roster(a,role,n=3):
            text,sizes=map_view(a,w,fixed,ids)
            send(root/lane,{'align.txt':text,**{f:(BASE/f).read_text() for f in ['ALIGN.md','align.py']}},issue)
            lock(root/lane/'sizes.json',sizes,issue)

def mappings(root,issue=False):
    mapper_inputs(root)
    a=alerts(root)
    result={k:[] for k in a}
    for group in 'MN':
        for lane,ids in roster(a,group,n=3):
            r=matching(root/lane)
            require(list(r)==ids,'assignment drift')
            for k,v in r.items(): result[k].append(v)
    require(all(len(rows)==2 for rows in result.values()),'missing alignment')
    lock(root/'mappings.json',result,issue)
    return result

def issue_inputs(root,issue=False):
    fixed,w=freeze(root)
    if issue: before(root)
    a=alerts(root)
    for letter in LETTERS:
        sheet={}
        for k,row in a.items():
            code=row.split('|')[1]
            if code.startswith(letter):sheet[code]=dict(row=row,issues=fixed[k]['issues'])
        sheet=dict(sorted(sheet.items()))
        text='\n\n'.join(i+'\n'+'\n'.join(str(j)+' '+v for j,v in enumerate(row['issues'],1)) for i,row in sheet.items())+'\n'
        send(root/letter,{'fixed.txt':text,'check.py':(BASE/'packet_adapter.py').read_text(),
                         **{f:(BASE/f).read_text() for f in ['EVIDENCE.md','schema.py']}},issue)
        lock(root/letter/'fixed.json',sheet,issue)
    return {r.split('|')[1]:k for k,r in a.items()}

def authored(root,issue=False):
    ids=issue_inputs(root)
    result={}
    withdrawn={}
    for letter in LETTERS:
        d=root/letter
        rows,reasons=packets(d,d/'cases.txt')
        result.update({ids[p['code']]:p for p in rows})
        withdrawn.update({ids[k]:v for k,v in reasons.items()})
    require(set(result)|set(withdrawn)==set(ids.values()) and not set(result)&set(withdrawn),'lost slots')
    lock(root/'proposals.json',result,issue)
    lock(root/'withdrawn.json',withdrawn,issue)
    return result
if __name__=='__main__':
    os.umask(0o077)
    root=Path(sys.argv[2])
    if sys.argv[1]=='open':
        mapper_inputs(root,True)
        issue_inputs(root,True)
    elif sys.argv[1]=='lock':
        r=authored(root,True)
        print('proposed',len(r),commit(r))
