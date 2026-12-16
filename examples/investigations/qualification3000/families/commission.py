from pathlib import Path
import os,sys,json,hashlib
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'enrollment'
def need(ok,why):
    if not ok:raise ValueError(why)
def store(p,content,issue):
    if isinstance(content,str):content=content.encode()
    if issue:
        p.parent.mkdir(mode=0o700,exist_ok=True,parents=True)
        with p.open('xb') as fp:fp.write(content)
    else:need(p.read_bytes()==content,'mismatched '+p.name)
def digest(data):
    return hashlib.sha256(data).hexdigest()
def encoded(data):
    return (json.dumps(data,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
def put(root,lane,name,content,issue):
    store(root/lane/name,content,issue)
def writers(root,issue):
    text=(OLD/'AUTHOR.md').read_text().replace('Create 15','Create 6').replace('01 through 15','01 through 06')
    rules=(OLD/'check.py').read_text().replace("need(len(packets)==15,'need 15 cases')","need(len(packets)==6,'need 6 cases')")
    for line in (HERE/'ASSIGNMENTS.txt').read_text().splitlines():
        lane=line[0]
        put(root,lane,'AUTHOR.md',text+'\nYour assignment is '+lane+'. '+line[2:]+'''
Keep your alert short and realistic. Include enough specificity to motivate parallel questions without listing a checklist. Where appropriate allow an independently verifiable new consequence not signaled by the alert. Keep evidence independent of the alert and of the proposed answers. Tie each assertion to clearly scoped records and allow a reviewer to check the minimal current sources at every stage. No tool commands, operational details, real people, harmful actions, access procedures, medical, financial, military, biological or safety-sensitive cases. Distinguish the technical scope at the time from any business action. No advice. Work alone. Record only the specified fields.
''',issue)
        put(root,lane,'check.py',rules,issue)
if __name__=='__main__':
    os.umask(0o077);writers(Path(sys.argv[1]),True)
