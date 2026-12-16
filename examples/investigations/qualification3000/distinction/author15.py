from pathlib import Path
import os,sys,json,hashlib
HERE=Path(__file__).resolve().parent
LAST=HERE.parent/'families'
sys.path.insert(0,str(LAST))
from commission import need,encoded,store,digest,put,OLD

def parser():
    src=(OLD/'check.py').read_text()
    return src.replace("need(len(packets)==15,'need 15 cases')","need(len(packets)==10,'need 10 cases')")

def authors(root,issue=False):
    doc=(OLD/'AUTHOR.md').read_text().replace('Create 15','Create 10').replace('01 through 15','01 through 10')
    lines=(HERE/'THEMES.txt').read_text().splitlines()
    need([s[0] for s in lines]==list('ABCDEFGH'),'assignment')
    for line in lines:
        lane=line[0]
        body=doc+'\nYour own assignment is '+lane+'. '+line[2:]+"""
Each event needs a genuinely distinct triggering mechanism as well as different evidence. Avoid merely varying a scope, exception or use permission. Do not prepend or repeat background. Show the technical question a SOC would really need to establish. Keep the evidence sufficient but concise. Stay away from detection or attack methods, weapons, safety, finance, medicine, biology, legal issues or real identifiers. Avoid code or procedures. Only write cases.txt directly. Never generate variants from a template.
"""
        put(root,lane,'AUTHOR.md',body,issue)
        put(root,lane,'check.py',parser(),issue)

if __name__=='__main__':
    os.umask(0o077)
    authors(Path(sys.argv[1]),True)
