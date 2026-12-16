from review17 import *
import screening15 as wave
from author15 import OLD
from commission import encoded as raw
from review15 import reuse
from types import SimpleNamespace
from collections import Counter
import importlib.util

def authors(root,issue=False):
    topics=(BASE17/'AREAS.txt').read_text().splitlines()
    need([line[0] for line in topics]==list('ABCDEFGH'),'areas')
    for line in topics:
        lane=line[0]
        prompt=(OLD/'AUTHOR.md').read_text()+'\nYour assignment is '+lane+'. '+line[2:]+'''
Use a broad range of actual initiating circumstances and unrelated causes, varying the substance, length, independent lines, relationships and evidence needed. Do not rely on new names, values, exceptions or policy variants to distinguish cases. Address technical misuse that would merit an investigation. Emphasize facts a SOC can verify, including benign alternatives. Give concise, readable records. No tactics, credentials, operational details, weaknesses, real data, steps to misuse or evade, weapons, medical, financial, biology or safety material. No tools or external services. Write only cases.txt using a heredoc. No generators. Do not report examples or individual status.
'''
        put(root,lane,'AUTHOR.md',prompt,issue)
        put(root,lane,'check.py',(OLD/'check.py').read_bytes(),issue)

def cases(root,issue=False):
    authors(root)
    spec=importlib.util.spec_from_file_location('intake_checker17',OLD/'check.py')
    checker=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    items={};pins={}
    for c in 'ABCDEFGH':
        p=root/c/'cases.txt'
        rows=checker.parse(p)
        need(len(rows)==15 and all(v['code'].startswith(c) for v in rows),'author or size')
        items.update({v['code']:v for v in rows})
        pins[c]=digest(p.read_bytes())
    need(len(items)==120,'incomplete supply')
    out={f'T{i:03}':items[k] for i,k in enumerate(sorted(items,key=lambda k:rank('wave17',k)),1)}
    store(root/'authors.json',encoded(dict(files=pins,packets=commit(out))),issue)
    return out

if __name__=='__main__':
    os.umask(0o077)
    root=Path(sys.argv[2])
    if sys.argv[1]=='issue':authors(root,True)
    elif sys.argv[1]=='freeze':print(len(cases(root,True)))
