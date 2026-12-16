from pathlib import Path
import json,sys
from check import need,verdict
from reader import digest

def openings(path,rows):
    lines=[[v.strip() for v in x.split('|')] for x in path.read_text().splitlines() if x.strip()]
    need(len(lines)==len(rows),'opening count')
    result={}
    for row,(idx,ruling,note) in zip(rows,lines):
        need(row['id']==idx and ruling in ('a','e','hold') and len(note)>10,'invalid opening for '+row['id'])
        result[idx]=dict(opening=ruling,basis=note)
    return result

def display(b):
    print(b['id'],b['org'],b['day'],b['interval'],'UTC')
    print(b['alert'])
    for k,v in b['sources'].items():
        print(k,v['label'],v['text'])
    for v in b['updates']:
        print(v['id'],'withdraws',v['withdraws'],v['text'])
    for q in b['issues']:
        print(q['id'],q['text'])
        print(' | '.join(label+' '+(' * '.join(options)) for label,options in zip(['Initial','After U','After V'],q['options'])))
    print()

def ruled(path,packets):
    lines=[[v.strip() for v in x.split('|')] for x in path.read_text().splitlines() if x.strip()]
    result={}
    for b in packets:
        live=[set(b['sources'])]
        for update in b['updates']:
            live.append((live[-1]-{update['withdraws']})|{update['id']})
        for issue in b['issues']:
            key=issue['id']
            need(lines,'missing decision '+key)
            idx,*cells,note=lines.pop(0)
            need(idx==key and len(note)>10,'invalid ruling for '+key)
            if cells==['hold']:
                result[key]=dict(hold=True,basis=note)
                continue
            need(len(cells)==3,'expected three phases for '+key)
            chosen=[]
            for i,cell in enumerate(cells):
                v=verdict(cell,live[i])
                need(all(v['answer']+':'+s in issue['options'][i] for s in v['sources']),
                     'unoffered proposal at '+key+' phase '+str(i))
                chosen.append(v)
            result[key]=dict(hold=False,basis=note,key=chosen)
    need(not lines,'unexpected extra decisions')
    return result

def inspect(folder):
    package=json.loads((folder/'packet.json').read_bytes())
    need(digest(folder/'opening.txt')==(folder/'locked').read_text(),'opening changed')
    return openings(folder/'opening.txt',package['opening']),ruled(folder/'rulings.txt',package['evidence'])

if __name__=='__main__':
    if sys.argv[1]=='open':
        package=json.loads(Path('packet.json').read_bytes())
        openings(Path('opening.txt'),package['opening'])
        code=digest(Path('opening.txt'))
        if not Path('locked').exists():
            with Path('locked').open('x') as f:
                f.write(code)
        need(Path('locked').read_text()==code,'preserve previous opening')
        for b in package['evidence']:
            display(b)
    elif sys.argv[1]=='check':
        first,second=inspect(Path.cwd())
        print('opening',len(first),'rulings',len(second),'holds',sum(v['hold'] for v in second.values()))
