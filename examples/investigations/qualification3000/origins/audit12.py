"""One original reserve ledger, with the full-only decision retained for comparison."""
from progress12 import *
from score12 import state
import public12,carry12,generate12,evaluate,selection12,detail9,chronology,corrections,followup9
import json,subprocess
from scores import align

DATA=HOME/'data'
detail9.STUDY=HOME
def plain(x):return json.loads(json.dumps(x))

def ordering(root):
    result=chronology.audit(root)
    def check(key,a,b,n,m):
        before,after=[list(root.glob(pattern)) for pattern in (a,b)]
        require(len(before)==n and len(after)==m and max(p.stat().st_mtime_ns for p in before)<
            min(p.stat().st_mtime_ns for p in after),key)
        result[key]=n*m
    check('all nominations before assignment','[PQ]?/plans.txt','plans-PQ.json',10,1)
    check('plans before challenge','[PQW]?/plans.txt','commit-WPQ.json',15,1)
    check('predictions before seal','F?/decisions.txt','early-decisions.json',2,1)
    check('seal before evidence instructions','early-decisions.json','?/fixed.txt',1,10)
    check('all supplements before keying','L?/supplement.txt','?/keys.txt',5,10)
    check('full reviews before primary links','I?/decisions.txt','X?/pairs.txt',2,2)
    check('full reviews before extra links','I?/decisions.txt','B?/pairs.txt',2,2)
    check('all review decisions before adjudications','[YZ]?/review.txt','[JK]?/rulings.txt',10,6)
    return result

def exposures(root,args):
    first,prior=history(*args)[4:]
    drop=set(read(root/'reopen.json'))
    added=read(root/'provisional.json')
    reserve=[v for k,v in prior.items() if k not in drop]+list(added.values())
    return corrections.validate(dict(proposed=corrections.exposure(read(root/'proposals.json').values()),
        incoming=corrections.exposure(added.values()),reserve=corrections.exposure(reserve),
        first=corrections.exposure(first.values())))

def verify():
    generate12.generate()
    public12.verify(DATA)
    detail9.validate()
    get=lambda name:read(DATA/(name+'.json'))
    results=get('summary');s=results['status']
    v=get('screen')
    evaluate.check(v,s)
    selection12.check()
    require(v['overall']['below_half']==get('selection')['features']['lower']['present'],'low group')
    q=Counter(results['identity']);r=v['overall']
    require(q['comparisons']==94150 and q['prior']==892 and q['held_final']==r['combined_flags']
       and q['reopened_final']==r['combined_reopened'],'combined outcomes')
    require(q['extra_pairs']['total']==r['extra_warnings'],'extra pair count')
    for row in (results['boundary'],q['extra_pairs']):
        p=Counter(row)
        require(p['cleared']+p['retained_warning']==p['total']==p['past']+p['peer'] and p['cleared']<=p['joint_distinct']
            and p['total']==p['joint_distinct']+p['quarantined_pairs'],'link totals')
    carry=get('carry')
    require(carry['first']['n']==100 and carry['first_commitment']==read(C11/'data/carry.json')['first_commitment'],'first group')
    require(carry['reserve']['n']==92+r['combined_net']==500-s['remaining'],'carry')
    require(all(n==100+carry['reserve']['n'] for n in carry['aliases'].values()),'aliases')
    correction=corrections.validate(get('corrections'))
    for group in ('first','reserve','incoming'):
        x=Counter(correction[group])
        require(x['cases']==carry[group]['n'] and 2*sum(carry[group]['issues'].values())==x['due'],'corrections')
    require(correction['proposed']['due']==2*results['proof']['objectives'],'scope before review')
    data=get('sensitivity')
    f=get('discovery')['frames']['all']
    totals=sum((Counter(x) for x in data.values()),Counter())
    require(all(totals[x]==f[y] for x,y in [('n','late'),('anticipated','anticipated'),('discovered','discovered'),('missing','late_missing')]),'timing')
    print('verified intake, baseline comparisons, review alternatives and carry')

def complete(root,args,issue):
    result=state(root,args,issue)
    for n,v in result.items():lock(DATA/(n+'.json'),v,issue)
    for name,value in [('carry',carry12.verify(root,args)),('detail',detail9.detail(root)),('corrections',exposures(root,args)),
            ('sensitivity',followup9.timing_sensitivity(root)),('screen',evaluate.ratings_for(root,args)),
            ('selection',selection12.calculate(selection12.create(root)))]:
        lock(DATA/(name+'.json'),plain(value),issue)
    stats=subprocess.check_output(['node',str(HOME/'recount12.mjs'),str(root),str(DATA)])
    lock(DATA/'recount.json',json.loads(stats),issue)
    verify()
    print({k:v for k,v in result['summary']['status'].items() if k!='commitments'})

if __name__=='__main__':
    os.umask(0o077)
    if len(sys.argv)==1:verify()
    else:
        root,*args=map(Path,sys.argv[2:])
        write=sys.argv[1]=='seal'
        lock(DATA/'order.json',ordering(root),write)
        complete(root,args,write)
