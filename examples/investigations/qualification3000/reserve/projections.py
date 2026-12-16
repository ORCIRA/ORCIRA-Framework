"""Replayable private intake. Readers and lineage reviewers receive different projections."""
from assignments import *

def frame(cases,previous):
    rows,pins=lin.legacy()
    proposals={**cases,**{f'L{j:03}':v for j,v in enumerate(audit_input(previous).values(),188)}}
    for k,p in proposals.items():
        rows[k]=dict(name='synthetic',summary=' / '.join([p['org'],p['mechanism'],p['alert']]),
                    alert=p['alert'],records=[r['text'] for r in p['sources'].values()]+[r['text'] for r in p['updates']])
    features={k:lin.features(r) for k,r in rows.items()}
    shapes={k:lin.shape(p) for k,p in proposals.items()}
    pairs=[]
    prior=[k for k in rows if k.startswith('L')]
    need(len(prior)==307,'prior count')
    for i,j in [*combinations(cases,2),*product(cases,prior)]:
        v=lin.similarity(features[i],features[j])
        def same(field):
            return j in proposals and lin.normalize(proposals[i][field])==lin.normalize(proposals[j][field])
        v.update(left=i,right=j,same_org=same('org'),same_mechanism=same('mechanism'),same_shape=shapes[i]==shapes.get(j))
        v['hold']=any(y for k,y in v.items() if k.startswith('same_'))
        v['cue']=v['hold'] or v['phrases']>0 or v['words']>=.24
        pairs.append(v)
    return rows,pins,pairs

def batch(cases,panel,part):
    ids=sorted(cases,key=lambda k:commit([panel,k]))
    return [projection(cases[k],k) for k in ids[part::2]]

def materials(cases,root,previous,issue):
    rows,pins,pairs=frame(cases,previous)
    def secure(p,v):
        if issue: store(p,v)
        else: need(read(p)==v,'changed '+p.name)
    def deliver(folder,files):
        if issue: folder.mkdir(mode=0o700)
        for f,s in files.items():
            if issue: (folder/f).write_text(s)
            else: need((folder/f).read_text()==s,'changed '+f)
    secure(root/'proposals.json',cases)
    secure(root/'proposal-lock.json',dict(inputs={f'{r}/{name}':digest(root/r/name) for r in 'ABC'
            for name in ['AUTHOR.md','cases.txt','prompts.txt','skipped.txt','check.py']},
            proposed=commit(cases),assignment=commit(read(root/'assignments.json')),legacy=pins,comparisons=commit(pairs)))
    secure(root/'pairs.json',pairs)
    for letter in 'YZ':
        for n in range(2):
            folder=root/(letter+str(n+1))
            b=batch(cases,letter,n)
            files={f:(EN/f).read_text() for f in ['READER.md','reader.py','check.py']}
            files['alerts.txt']='\n\n'.join(present(p,False) for p in b)+'\n'
            deliver(folder,files)
            secure(folder/'packet.json',b)
    for role in ('I1','I2'):
        files={f:(EN/f).read_text() for f in ['LINEAGE.md','CHECKER.md','lineage_reader.py','check.py']}
        files['CHECKER.md']=files['CHECKER.md'].replace('120 new',str(len(cases))+' new').replace(
            'an earlier development inventory','307 earlier development and prior intake examples')+"""
Check whether the primary mechanism of any R case repeats the eight prior intake themes of account activity and identity attribution, service failure and recovery, software release artifacts, endpoint activity versus presence, transaction consistency, accidental privacy visibility, physical custody or telemetry reliability. Flag any such primary overlap even if it looks like a unique case. Secondary facts about these themes are allowed. Examine all R evidence, including revisions and compare suspect relatives even if beyond the suggested nearest examples. Do not investigate technical methods or open any external resources.
"""
        files['frame.txt']=lin.packet(rows,pairs,role)
        deliver(root/role,files)
        secure(root/role/'evidence.json',rows)
    return rows,pairs

def prepare(root,previous):
    cases=authored(root)
    rows,pairs=materials(cases,root,previous,True)
    print('proposals',len(cases),'questions',sum(len(v['claims']) for v in cases.values()),
          'pairs',len(pairs),'holds',sum(r['hold'] for r in pairs),'cues',sum(r['cue'] for r in pairs),
          'lock',commit(read(root/'proposal-lock.json')))

if __name__=='__main__':
    os.umask(0o077)
    prepare(*map(Path,sys.argv[1:]))
