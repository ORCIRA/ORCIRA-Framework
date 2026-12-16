"""Project independent assignments without crossing evidence and evaluation roles."""
from classify import *
import re
from importlib.util import spec_from_file_location,module_from_spec

def module(name,path):
    spec=spec_from_file_location(name,path)
    obj=module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

SEP=HERE.parent/'separation'
sys.path.insert(0,str(SEP))
import split, register
from split import inventory, read, commit, text_packet, history
reader=module('reading',OLD/'reader.py')


def authored(root,issue=False):
    writers(root,False)
    parsed={};pins={}
    # Use the already checked, purpose-limited parser only, no submitted code.
    parser=(OLD/'check.py').read_text().replace("need(len(packets)==15,'need 15 cases')","need(len(packets)==6,'need 6 cases')")
    ns={'__name__':'parse_six'}
    exec(compile(parser,'six.py','exec'),ns)
    for c in 'ABCD':
        p=root/c/'cases.txt'
        records=ns['parse'](p)
        need(all(x['code'][0]==c for x in records),'assignment')
        parsed.update({x['code']:x for x in records})
        pins[c]=digest(p.read_bytes())
    need(len(parsed)==24,'author count')
    roster={f'T{i:03}':parsed[t] for i,t in enumerate(sorted(parsed,key=lambda k:rank('14',k)),1)}
    store(root/'authors.json',encoded(dict(files=pins,commitment=commit(roster))),issue)
    return roster


def populations(root,prev,args):
    first,reserve,_=inventory(args)
    s=read(prev/'screened.json')
    need(commit(s)==read(SEP/'data/sensitivity.json')['register_digest'],'prior register')
    current={k:reserve[k] for k in s['survivors']}
    need(all(commit(p)==s['survivors'][k] for k,p in current.items()),'changed survivor')
    need(not set(s['reopen'])&current.keys() and len(current)==86 and set(s['pending']+s['standing'])==set(current),'prior holds')
    new=authored(root)
    allcases={**first,**current,**new}
    need(len(allcases)==210,'duplicate assignment')
    return first,current,new,allcases


def material(cases,details):
    result={}
    for k,p in cases.items():
        tests=sorted((q['text'] for q in p['claims']),key=lambda s:rank('test',s))
        lines=['Concern: '+p['alert'],'Tests: '+' / '.join(tests)]
        if details:
            lines.extend(['Mechanism to examine: '+p['mechanism'],*text_packet(p)['records']])
        result[k]='\n'.join(lines)
    return result


def family(root,prev,args,issue=False):
    need(calibrate(root,False)['passed'],'controls did not validate')
    cases=populations(root,prev,args)[-1]
    items=material(cases,False)
    groups={}
    for letter in 'LM':
        keys=sorted(cases,key=lambda k:rank('coverage',letter,k))
        for i in range(3):
            lane=letter+str(i+1)
            groups[lane]=assign(root,lane,{k:items[k] for k in keys[i::3]},issue)
    return groups


def assessments(root,lanes,lock,issue):
    r=received(root,lanes,check,lock,issue)
    views={}
    for lane,rows in r.items():
        panel=views.setdefault(lane[0],{})
        need(not set(panel)&rows.keys(),'duplicate vote')
        panel.update(rows)
    a,b=views.values()
    need(a.keys()==b.keys(),'missing panel')
    return a,b


def referral(root,prev,args,issue=False):
    lanes=family(root,prev,args)
    a,b=assessments(root,lanes,'initial-ratings',issue)
    cases=populations(root,prev,args)[-1]
    needs={k for k in cases if any(v[k][0]=='X' or v[k][1]=='unsure' for v in [a,b])}
    others=sorted(set(cases)-needs,key=lambda k:rank('review sample',k))
    chosen=needs|set(others[:(len(others)+9)//10])
    items=material({k:cases[k] for k in chosen},True)
    judges={}
    for letter in 'UV':
        ids=sorted(items,key=lambda k:rank('read',letter,k))
        n=(len(ids)+39)//40
        for i in range(n):
            lane=letter+str(i+1)
            judges[lane]=assign(root,lane,{k:items[k] for k in ids[i::n]},issue)
    return (a,b),needs,judges


def reading(root,issue=False):
    cases=authored(root)
    lanes={}
    for letter in 'YZ':
        ids=sorted(cases,key=lambda k:rank(letter,k))
        for i in range(2):
            lane=letter+str(i+1)
            records=[];links={}
            for k in ids[i::2]:
                p=cases[k]
                new={s:p[s] for s in ('org','day','interval','alert','sources','updates')}
                order=sorted(range(len(p['claims'])),key=lambda j:rank(lane,k,j))
                new.update(id=k,claims=[p['claims'][j]['text'] for j in order])
                records.append(new)
                links[k]=order
            for name in ['READER.md','reader.py','check.py']:
                put(root,lane,name,(OLD/name).read_bytes(),issue)
            put(root,lane,'packet.json',encoded(records),issue)
            put(root,lane,'alerts.txt','\n\n'.join(reader.present(v,False) for v in records)+'\n',issue)
            lanes[lane]=links
    return lanes


if __name__=='__main__':
    os.umask(0o077)
    root,*dirs=map(Path,sys.argv[2:])
    if sys.argv[1]=='seal':print('commissioned',len(authored(root,True)))
    elif sys.argv[1]=='reading':print([len(v) for v in reading(root,True).values()])
    elif sys.argv[1]=='families':print([len(v) for v in family(root,dirs[0],dirs[1:],True).values()])
    elif sys.argv[1]=='review':print([len(v) for v in referral(root,dirs[0],dirs[1:],True)[-1].values()])
