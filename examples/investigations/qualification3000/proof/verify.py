from pathlib import Path
from collections import Counter
import re

def need(ok,msg):
    if not ok: raise ValueError(msg)

def parse(folder):
    views=(folder/'views.txt').read_text().strip().split('\n\n')
    lines=(folder/'votes.txt').read_text().splitlines()
    full=(folder/'TASK.md').is_file()
    need(len(lines)==len(views)>0,'length mismatch')
    output={}
    for view,row in zip(views,lines):
        tag=view.split()[1]
        keys=set(re.findall(r'^([A-Z])\. ',view,flags=re.M))
        fields=row.split('|')
        need(len(fields)==(5 if full else 3) and all(x and x==x.strip() for x in fields),tag+' format')
        code,y,*sets,reason=fields
        need(tag==code and tag not in output and y in ('y','n','u'),tag+' order or label')
        need(len(reason)>=8 and len(reason.split())<=(40 if full else 30),tag+' basis')
        if full:
            proof,context=sets
            for group in sets:
                need(group=='-' or (''.join(sorted(set(group)))==group and set(group)<=keys),tag+' invalid records')
            need((y=='u' or proof!='-') and not (set(proof)&set(context)-{'-'}),tag+' proof')
        output[tag]=(y,*sets,reason)
    return output
if __name__=='__main__':print(Counter(x[0] for x in parse(Path.cwd()).values()))
