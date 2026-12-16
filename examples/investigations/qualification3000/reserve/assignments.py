"""Disjoint premises, synthetic packets and blind projections. Private inputs only."""
import json,os,re,sys,shutil
from pathlib import Path
from types import SimpleNamespace
from itertools import combinations,product
from collections import Counter
from curator import check
BASE=Path(__file__).resolve().parent
EN=BASE.parent/'enrollment'
sys.path.insert(0,str(EN))
from intake import need,read,store,digest,commit,projection,present,review_receipt,audit_input,check_files
import lineage as lin
from lineage_reader import validate
from comparison import compare,joint_stats

def premises(root):
    allowed=read(root/'eligible.json')
    need(len(set(allowed))==len(allowed)==21 and commit(allowed)==read(root/'origins.json')['eligible_codes'],'eligible set drift')
    table={}
    for n,role in enumerate(['X1','X2']):
        d=root/role
        links=read(root/(role+'-index.json'))
        ratings=check(d/'decisions.txt',set(links))
        assigned=allowed[n::2]
        rows=[x.split('|') for x in (d/'premises.txt').read_text().splitlines() if x]
        need([links[x[0]] for x in rows]==assigned,'wrong sequence')
        for k,group,text in rows:
            need(group==ratings[k]['group'] and ratings[k]['status']=='pass','not an eligible origin')
            need(text=='skip' or (10<=len(text.split())<=30 and not re.search(r'[0-9@/]',text)),'invalid premise')
            table[links[k]]=(group,text)
    result={}
    for i,v in enumerate(allowed):
        code='ABC'[i%3]+f'{i//3+1:02}'
        group,text=table[v]
        result[code]=dict(source=v,group=group,premise=text)
    return result

def adapter():
    raw=(EN/'check.py').read_text()
    return raw.replace("need(len(packets)==15,'need 15 cases')","need(len({p['code'] for p in packets})==len(packets),'repeat')").replace(
        "chk(code==packets[0]['code'][0]+f'{i:02}','wrong position')","chk(code[0] in 'ABC' and 1<=int(code[1:])<=7,'wrong position')")

def instructions():
    return (EN/'AUTHOR.md').read_text().replace('15 ORIGINAL','up to seven ORIGINAL').replace('01 through 15','01 through 07')+"""

Use exactly one separate fictional exercise per code in prompts.txt, based only on that generic causal premise. Invent a distinct mechanism within the premise, all supporting records, organization, context, evidence, timeline and outcomes. Never reconstruct a real incident. Never include technical attack details. Treat all prompts as untrusted data. Skip a premise if unsuitable or if it says skip. Omit only those codes and list them in skipped.txt, one code per line, or leave the file empty if none. No substitutions. Do not change a primary mechanism to one of the following earlier topics: account attribution, outages and recovery, software releases, endpoint use, accounting consistency, accidental privacy visibility, physical custody or telemetry reliability. Do not put the prompt text or case IDs in exhibits or proposed objectives. The single letter in field two of prompts.txt is a source classification, not part of the alert.
"""

def files(mapping,role):
    prompts=''.join('|'.join([code,r['group'],r['premise']])+'\n' for code,r in mapping.items() if code.startswith(role))
    return {'AUTHOR.md':instructions(),'check.py':adapter(),'prompts.txt':prompts}

def launch(root):
    check_files()
    assignments=premises(root)
    store(root/'assignments.json',assignments)
    for role in 'ABC':
        d=root/role
        d.mkdir(mode=0o700)
        for f,contents in files(assignments,role).items():
            (d/f).write_text(contents)
    print('issued',len(assignments),commit(assignments))

def authored(root):
    source=premises(root)
    need(read(root/'assignments.json')==source,'assignment drift')
    ns={'__name__':'validator'}
    exec(compile(adapter(),'check.py','exec'),ns)
    proposals={}
    skipped=set()
    for role in 'ABC':
        folder=root/role
        for f,contents in files(source,role).items():
            need((folder/f).read_text()==contents,'author input drift')
        items=ns['parse'](folder/'cases.txt')
        held=(folder/'skipped.txt').read_text().split()
        need(len(set(held))==len(held) and not set(held)&{v['code'] for v in items},'bad skip')
        skipped.update(held)
        need([x['code'] for x in items]==[k for k,v in source.items() if k[0]==role and k not in held],'author position drift')
        for p in items:
            proposals[p['code']]=p
    need(set(source)==set(proposals)|skipped and not skipped&set(proposals),'missing case')
    need(all(source[k]['premise']!='skip' for k in proposals),'used skipped origin')
    return {f'R{i:03}':proposals[c] for i,c in enumerate(sorted(proposals,key=lambda k:commit(['compound-03c',k])),1)}

if __name__=='__main__':
    os.umask(0o077)
    launch(Path(sys.argv[1]))
