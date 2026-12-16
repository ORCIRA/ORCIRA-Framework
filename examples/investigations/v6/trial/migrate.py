"""Re-author selected simulations. Preserve the old files, sources and historical clock separately."""
from pathlib import Path
from collections import Counter, defaultdict
import csv, hashlib, json, sys
from datetime import datetime, timedelta, timezone
from urllib.parse import quote,unquote
HOME=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,data):
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def short(k):return k.split(':')[-1]
def number(k):return int(short(k).split('-')[-1])
def table(p,rows):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
definition=HOME.parent/'shared/core.definition.json'
PIN='b1e21203703a9c63a0c9caf8242373304292b4ff984f2ac8a347247693b83f21'
# Explicitly identify the original claim, criterion and alternative under test.
claims={
 ('level-004',4):('local guest permission','new guest-read entry in O63','display-only change'),
 ('level-038',4):('draft V38 published','V38 listing state completed','preview only'),
 ('01',3):('M01 carried A01','MIME inventory for B01','part stripped'),
 ('01',12):('P01 loaded F01','file identity and digest','viewer only'),
 ('03',3):('M03 submitted internally','authenticated submission record','external ingress'),
 ('05',3):('E05 fresh interactive sign-in','S05 issued without parent','refresh'),
 ('07',4):('direct grant to U07','individual grantee on D07','inherited role'),
 ('07',9):('renewal by O07','active assignment before O07','new binding'),
 ('08',5):('new S08 issued','no prior session or renewal','existing renewal'),
 ('09',3):('E9 changed anonymous read','committed revision R9','preview only'),
 ('10',7):('F10 carried J10 report','job identifier and content reference','concurrent job'),
 ('17',3):('R17 entered queue','J17 recorded as new job','preview or rejection'),
 ('19',5):('F19 transferred application data','nonzero application payload','setup only'),
 ('19',12):('P19 scheduled backup','image digest equals scheduled build','sync client'),
 ('20',3):('F20 carried application data','bidirectional application traffic','rejected attempt')}
# Scope only to named members. Incomplete populations never turn into a complete finding.
members={'level-008':['survey A final','survey B final'],'level-049':['Box49A','Box49B','Box49C'],
         '01':['B01 M01 delivered revision A01'],'04':['M04'],'05':['P05 portal acceptance'],
         '07':['P07'],'20':['S20 support channel']}
paired={('07',3):[('directory commit D07',3),('privilege journal J07',2)],
        ('19',18):[('host ledger K19',7),('network sensor N19',4)],
        ('level-014',4):[('public archive H4',4),('attachment A14 acquisition and receipt',3)]}

def run(history,out,definition=definition,expected=PIN,namespace="replay6",annotate=None):
    g=read(definition)
    pin=dict(id=g['id'],version=g['version'],artifact='core.definition.json',sha256=sha(definition))
    assert pin['sha256']==expected
    Q={short(q['id']):q for q in g['questions']}
    E={short(t['id']):t for t in g['transitions']}
    rule=lambda k:(Q[k]['metadata']['source']['references'] or [{}])[0].get('rule',k)

    out.mkdir(exist_ok=True,parents=True)
    (out/'records').mkdir(exist_ok=True)
    (out/'plans').mkdir(exist_ok=True)
    originals={p['id']:p for f in (history/'original-twenty').glob('*.json') for p in read(f) if isinstance(p,dict) and 'steps' in p}
    levels={f"level-{c['rank']:03}":c for c in read(history/'level2/cases.json')}
    values=read(HOME/'inputs/level.json')+read(HOME/'inputs/old.json')
    matches=read(HOME/'inputs/matches.json')
    additions=defaultdict(dict)
    for v in values:
        assert v['value'] and 0<min(v['sources'])<=max(v['sources'])<=v['step']
        assert v['field'] not in additions[v['case'],v['step']]
        additions[v['case'],v['step']][v['field']]=v
    match={m['case']:m for m in matches}
    cases=sorted(set(match)|{v['case'] for v in values})
    parents=read(HOME/"inputs/parents.json")
    assert set(cases)==set(parents)
    assert len(cases)==47 and len(match)==13 and len(values)==74
    summary=[];audit=[];archive=[];evidence=[]
    for cid in cases:
        level=cid.startswith('level-')
        parentFile=history/('level2' if level else 'original-twenty')/'records'/(cid+'.record.json')
        prev=read(parentFile)
        assert prev['definitionReferences'][0]['sha256']=='1aacd8c89992c1caacf57a8fd785014206f138491d965f90867c9a1b3c16acb2'
        raw=prev['entries'];index={v['id']:v for v in raw}
        orig=(levels if level else originals)[cid]
        def rows(t):return {number(x['id']):x for x in raw if x['type']==t}
        vs,aa,obs=map(rows,['QuestionInstance','Assessment','Observation'])
        cidHash=sha(parentFile)
        assert parents[cid]==cidHash, cid
        key=lambda n:'urn:orcira:'+namespace+':'+cid+':'+quote(str(n),safe='-._')
        steps={}
        for n,v in vs.items():
            k=short(v['questionId'])
            if k not in Q:
                archive.append(dict(case=cid,step=n,question=k,recordHash=cidHash,answer=aa[n]['outcome'],text=aa[n]['rationale']))
                continue
            x=orig['steps'][n-1]
            if level:
                named,parent,answer,statement=x[:4];deps=[parent] if parent else []
            else:
                named,parent,answer,statement=x['q'],x.get('from',0),x['answer'],x['evidence']
                deps=x.get('inputs',[])
            assert (named,answer)==(k,aa[n]['outcome'])
            assert [number(i['entryId']) for i in aa[n]['inputs'] if index[i['entryId']]['type']=='Assessment']==deps
            assert parent==(number(v['origin']['originDecisionId']) if v['origin']['kind']=='transition' else 0)
            fields=dict(v['subjectBindings'])
            extra=additions.get((cid,n),{})
            assert set(Q[k]['parameters'])-{'window'}-fields.keys()==set(extra)
            for name,info in extra.items():
                fields[name]=key('scope-'+info['value'])
                evidence.append(dict(**info,sourceText=' | '.join(obs[j]['statement'] for j in info['sources'])))
            context={}
            if (cid,n) in claims:
                context=dict(zip(['hypothesisId','criterionId','alternativeId'],claims[cid,n],strict=True))
            if k=='inventory':
                assert answer=='unknown'
                context={'manifestId':fields['sourceId'],'memberTest':fields['disposition']}
            if cid=='17' and n==13:
                # R17 remains the event. P17 is the population anchor for the rate under examination.
                context['effectSubject']=fields['subject']
                fields['subject']=vs[parent]['subjectBindings']['subject']
            external=[i for i in deps if short(vs[i]['questionId']) not in Q]
            deps=[i for i in deps if i not in external]
            step=dict(n=n,k=k,fields=fields,answer=answer,statement=obs[n]['statement'],time=v['timeContext'],
                      parent=parent,deps=deps,archive=external,context=context,extra=extra,
                      reason=v['origin']['rationale'],source=n)
            if cid in match and match[cid]['step']==n:
                m=match[cid];assert k in ('Q150','Q82') and m['match']=='yes'
                new='match-'+str(n)
                steps[new]={**step,'k':{'Q150':'Q8','Q82':'Q10'}[k],'answer':'yes','n':new,
                    'statement':m['evidence'],'reason':'Locate the same event in '+m['source']+' before validating that record.','deps':[parent]}
                step.update(parent=new,statement=m['validation'],deps=deps+[new])
            steps[n]=step
        # Establish the support plan independently of the generated answer inputs.
        for n,s in steps.items():
            s.update(children=[],v=key('visit-'+str(n)),a=key('answer-'+str(n)),o=key('obs-'+str(n)+'-0'))
            k=s['k'];p=steps.get(s['parent']);edge=None
            if p:
                edge=E[p['k']+'-'+p['answer']+'-'+k]
                p['children'].append(s)
            else:assert Q[k]['id'] in g['entryQuestionIds']
            s['edge']=edge
            fixed=p and edge['metadata']['scopeRule']=='same-event'
            if fixed:assert p['fields']==s['fields'] and p['time']==s['time'],(cid,n,k)
            s['event']=p['event'] if fixed else key('event-'+str(n))
            s['family']=key('exhibit-'+str(s['source']))
            s['record']=key('record-'+str(s['source']))
            if rule(k) in ('primary-validation','independent-validation'):
                s['family'],s['record']=p['family'],p['record']
            if cid in match:
                m=match[cid];origin=steps['match-'+str(m['step'])]['parent']
                if n==origin:s['family']=key(m['primary'])
                if isinstance(n,str) or n==m['step']:s['family']=key(m['source'])
            if (cid,n) in paired:s['family']=key(paired[cid,n][0][0])
        entries=[]
        def add(typ,ident,**attrs):
            clock=datetime(2026,12,15,12,tzinfo=timezone.utc)+timedelta(seconds=len(entries))
            entries.append(dict(type=typ,id=ident,recordedAt=clock.isoformat().replace('+00:00','Z'),attribution={'actorId':key('actor')},**attrs))
        add('Actor',key('actor'),kind='system',label='ORCIRA simulation replay',identityStatus='selfDeclared')
        plan=dict(version=g['version'],investigationId=key('history'),visits={})
        for n,s in steps.items():
            k=s['k'];p=steps.get(s['parent']);edge=s['edge'];ans=s['answer'];j=s['source']
            metadata=dict(eventId=s['event'],recordId=s['record'],sourceFamily=s['family'],context=s['context'])
            if k=='inventory':
                metadata.update(members=members[cid],scopeStatus='bounded named members only' if cid.startswith('level') else 'observed subset only')
            prior=[dict(entryId=steps[m]['a'],role='context') for m in s['deps']]
            req=dict(questionId=Q[k]['id'],subjects=s['fields'],window=s['time'],findings=prior,**metadata)
            origin=dict(kind='entry',rationale=s['reason'])
            if p:
                origin.update(kind='transition',originDecisionId=key('decision-'+str(p['n'])))
                req['lead']=dict(edge=edge['id'],from_=p['a'],basis=p['o'],reason=s['reason'])
                req['lead']['from']=req['lead'].pop('from_')
            plan['visits'][s['v']]=req
            metadata.update(originalVisit=vs[j]['id'],scopeSources=s['extra'])
            add('QuestionInstance',s['v'],definitionRef=pin,questionId=Q[k]['id'],subjectBindings=s['fields'],
                timeContext=s['time'],metadata=metadata,parameterBindings=dict(s['fields'],window=s['time']),origin=origin)
            links=[dict(target=c['v'],transition=c['edge']['id'],eventId=c['event'],subjects=c['fields'],interval=c['time']) for c in s['children']
                   if c['edge']['metadata']['scopeRule']=='linked-scope']
            inputs=[]
            sources=paired.get((cid,n),[(None,j)])
            for pos,(label,src) in enumerate(sources+[(None,i) for i in s['archive']]):
                ext=pos>=len(sources)
                ref=key(f'ref-{n}-{pos}');ob=key(f'obs-{n}-{pos}')
                material=key('original-'+str(src)+(('-'+label) if label else ''))
                meta=dict(materialId=material,sourceFamily=key(label) if label else s['family'] if not ext else key('archive-'+str(src)),
                          recordId=s['record'] if not pos else material,observation=obs[src]['id'],parentHash=cidHash)
                if k=='Q136':meta['validationRef']=obs[j]['id']
                text=obs[src]['statement'] if pos else s['statement']
                add('EvidenceReference',ref,description=obs[src]['statement'],metadata=meta,
                    source=dict(label=label or ('Archived context' if ext else 'Historical simulation exhibit')+' '+str(src),
                                provenanceStatus='Synthetic observation pinned to its original simulation.'),
                    availability='unavailable',locatorAbsentReason='Synthetic record. Source observation and parent digest are retained in metadata.')
                add('Observation',ob,statement=text,evidenceRefIds=[ref],eventTime=s['time'],method='Review scoped historical simulation material',
                    independentlyVerified=False,metadata=dict(examinedFor=s['v'],eventId=s['event'],links=links if not pos else [],
                    priorObservation=obs[src]['id'],originalTime=obs[src]['eventTime'],archiveContext=ext))
                inputs.append(dict(entryId=ob,role='context' if ext else {'yes':'supports','no':'contradicts','unknown':'context'}[ans]))
            add('Assessment',s['a'],targetInstanceId=s['v'],outcome=ans,inputs=inputs+prior,method='Apply the documented question to the cited material.',
                applicability=aa[j]['applicability'],rationale=s['statement'],
                **({'unknownReasons':aa[j]['unknownReasons']} if ans=='unknown' else {}))
            sel=[dict(transitionId=c['edge']['id'],targetInstanceId=c['v']) for c in s['children']]
            add('Decision',key('decision-'+str(n)),targetInstanceId=s['v'],selectedAssessmentId=s['a'],
                selectedInputIds=[s['a']]+([s['o']] if links else []),disposition='transition' if sel else 'retain',
                rationale='Preserve the selected leads for review.' if sel else 'Keep this finding. Other leads are independent.',
                policyStatus={'status':'notApplicable'},authorityStatus={'status':'notApplicable'},
                limitations=['Synthetic replay only. No case disposition.'],**({'selections':sel} if sel else {}))
            audit.append(dict(case=cid,visit=n,oldVisit=j,question=k,answer=ans,parent=s['parent'],route=short(edge['id']) if edge else '',
                              findingInputs=' '.join(map(str,s['deps'])),archiveInputs=' '.join(map(str,s['archive'])),statement=s['statement']))
        assert len(steps)==sum(short(v['questionId']) in Q for v in vs.values())+int(cid in match)
        record=dict(snapshotId=key('snapshot'),investigationId=key('history'),contractRef=g['contractRef'],producer=dict(label='Core simulation replay',version=g['version']),
           recordedAt=entries[-1]['recordedAt'],scope=dict(purpose='Replay of a historical simulation with a logical clock.',
           subjectBoundary=sorted(set(s['fields']['subject'] for s in steps.values()))),definitionReferences=[pin],dependencies=[],entries=entries,
           completeness=dict(exchangeScope='full',meaning='Investigative visits only. Original record retained separately.'),
           omissions=[],losses=[],view={'mode':'historical'},metadata=dict(caseId=cid,sourceHash=cidHash,illustrative=True))
        if annotate:annotate(record,plan,steps,Q)
        write(out/'records'/(cid+'.json'),record);write(out/'plans'/(cid+'.json'),plan)
        summary.append(dict(case=cid,visits=len(steps),addedFields=sum(len(s['extra']) for s in steps.values()),insertedSearch=int(cid in match),
            unknown=sum(s['answer']=='unknown' for s in steps.values()),archived=len(vs)-len(steps)+int(cid in match),
            oldDigest=cidHash,recordHash=sha(out/'records'/(cid+'.json')),planHash=sha(out/'plans'/(cid+'.json'))))
        assert sha(parentFile)==cidHash
    assert len(summary)==47 and len(audit)==341 and len(evidence)==74
    table(out/'simulations.csv',summary);table(out/'visits.csv',audit);table(out/'archived.csv',archive);table(out/'fields.csv',evidence)
    print(len(summary),len(audit),len(evidence),len(archive),Counter(v['answer'] for v in audit))

if __name__=='__main__':run(*map(Path,sys.argv[1:]))
