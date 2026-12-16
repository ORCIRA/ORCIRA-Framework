from datetime import date,time
from pathlib import Path
import re

def require(ok,msg):
    if not ok: raise ValueError(msg)

def parse_alerts(d):
    letter=(d/'assignment.txt').read_text()[0]
    result={}
    for i,line in enumerate((d/'alerts.txt').read_text().splitlines(),1):
        tag,code,org,cause,day,window,alert=line.split('|')
        require(tag=='@' and code==letter+f'{i:02}','position')
        require(all(x and x==x.strip() for x in (org,cause,day,window,alert)),'white space')
        require(re.fullmatch(r'\d\d:\d\d-\d\d:\d\d',window) and re.fullmatch(r'\d{4}-\d\d-\d\d',day),'time format')
        x,y=window.split('-')
        require(time.fromisoformat(x)<time.fromisoformat(y) and date.fromisoformat(day)<date(2026,12,1),'date')
        require(len(alert.split())>=12 and len(cause.split())>=2,'scope')
        result[code]=line
    for j in (2,3,6):
        require(len({v.split('|')[j].casefold() for v in result.values()})==len(result)==10,'repeated or missing')
    return result
if __name__=='__main__': print('validated',len(parse_alerts(Path.cwd())))
