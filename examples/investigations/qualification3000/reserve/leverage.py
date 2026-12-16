"""Anonymous link influence. A removed label is a sensitivity check only."""
from sensitivity import Counter,connect,Path,json,write,sys,require
FIELDS=['event','org','ref']

def count(rows):
    groups=connect(rows,FIELDS)
    return len(groups),max(map(len,groups),default=0)

def remove(rows,field,excluded):
    return [dict(row,**{field:[t for t in row[field] if t not in excluded]}) for row in rows]

def impact(rows):
    n,largest=count(rows)
    report={'n':len(rows),'groups':n,'largest':largest}
    for f in ['org','ref']:
        uses=Counter(k for row in rows for k in row[f])
        frequent={k for k,v in uses.items() if v>=3}
        shared=[k for k,v in uses.items() if v>1]
        held=[count(remove(rows,f,{k})) for k in shared]
        trial,maximum=count(remove(rows,f,frequent))
        require(all(c>=n and m<=largest for c,m in held),'removal joined groups')
        report[f]=dict(shared=len(shared),frequent=len(frequent),max_uses=max(uses.values(),default=0),
            dominant_relief=max((c-n for c,m in held),default=0),smallest_largest=min((m for c,m in held),default=largest),
            changes=sum(c>n for c,m in held),broad_omission_groups=trial,broad_omission_largest=maximum)
    return report

if __name__=='__main__':
    tables=json.loads(Path(sys.argv[1]).read_bytes())
    result={k:impact(v) for k,v in tables.items()}
    print(result)
    write(Path(sys.argv[2]),result)
