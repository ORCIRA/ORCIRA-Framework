from intake14 import *
import questions as asked


def groups(cases):
    ids=sorted(cases,key=lambda k:rank('plan',k))
    return {f'W{i+1}':ids[i::2] for i in range(2)}


def observations(p):
    return '\n'.join([s['label']+' / '+s['text'] for s in p['sources'].values()])


def opening(root,issue=False):
    cases=authored(root)
    for label,ids in groups(cases).items():
        lines=[k+' | '+cases[k]['org']+' | '+cases[k]['day']+' '+cases[k]['interval']+' UTC\n'+cases[k]['alert'] for k in ids]
        for name,val in [('prompts.txt','\n\n'.join(lines)+'\n'),('sizes.json',encoded([(k,0) for k in ids])),
                         ('PLANNING.md',(HERE/'PLANNING.md').read_bytes()),('questions.py',(HERE/'questions.py').read_bytes())]:
            put(root,label,name,val,issue)
    return cases


def more(root,issue=False):
    cases=opening(root)
    plans={};pins={}
    for label in groups(cases):
        plans.update(asked.parse(root/label,'first'))
        pins[label]=digest((root/label/'plans.txt').read_bytes())
    store(root/'frozen-plan.json',encoded(pins),issue)
    for label,ids in groups(cases).items():
        lines=[k+'\n'+observations(cases[k]) for k in ids]
        put(root,label,'evidence.txt','\n\n'.join(lines)+'\n',issue)
        put(root,label,'FOLLOW.md',(HERE/'FOLLOW.md').read_bytes(),issue)
    return cases,plans


def mapping(root,issue=False):
    cases,plans=more(root)
    follow={};pins={}
    for label in groups(cases):
        follow.update(asked.parse(root/label,'follow'))
        pins[label]=digest((root/label/'additions.txt').read_bytes())
    store(root/'frozen-extra.json',encoded(pins),issue)
    result={}
    def lines(items):
        return '\n'.join(f'{i}. {q}' for i,q in enumerate(items,1)) if items else '(none)'
    for label in ('G1','G2'):
        sizes=[];material=[];keys={}
        for k in sorted(cases,key=lambda k:rank('map',label,k)):
            p=cases[k]
            order=sorted(range(len(p['claims'])),key=lambda n:rank('map-order',label,k,n))
            keys[k]=order
            material.append('\n'.join(['## '+k,p['org']+' / '+p['day']+' '+p['interval']+' UTC',
               p['alert'],observations(p),'P',lines(plans[k]),'Q',lines(follow[k]),
               'Facts',lines([p['claims'][n]['text'] for n in order])]))
            sizes.append([k,[len(order),len(plans[k]),len(follow[k])]])
        for name,value in [('material.txt','\n\n'.join(material)+'\n'),('sizes.json',encoded(sizes)),
                           ('questions.py',(HERE/'questions.py').read_bytes()),('MAP.md',(HERE/'MAP.md').read_bytes())]:
            put(root,label,name,value,issue)
        result[label]=keys
    return result,plans,follow


if __name__=='__main__':
    os.umask(0o077)
    {'start':opening,'follow':more,'map':mapping}[sys.argv[1]](Path(sys.argv[2]),True)
