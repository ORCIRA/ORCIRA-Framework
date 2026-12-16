"""Reduce the pinned historical operator reports to operational facts for offline review."""
import sys,re,html,json,hashlib,collections
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def keep(path,text):
    path.parent.mkdir(exist_ok=True,parents=True)
    if not path.exists():path.write_text(text)
    assert path.read_text()==text
def source(root,k,r):
    data=(root/'Sources'/(k+'.html')).read_bytes()
    assert sha(data)==r['digest']
    page=re.sub(r'(?is)<(script|style|nav|footer|pre|code)\b.*?</\1>',' ',data.decode(errors='replace'))
    result=[]
    for para in re.findall(r'(?is)<p\b[^>]*>(.*?)</p>',page):
        line=' '.join(html.unescape(re.sub(r'<[^>]*>','',para)).split())
        if len(line)<66 or re.search(r'(?i)cookie|your browser|privacy policy|copyright|subscribe|download our|learn more|press release|coming soon|product updates|contact us|sign up|terms of|javascript|all rights|newsletter|twitter|webinars|pricing|web site|https?://|@|^\{|weapon|gunfire|malware|attack|exploit|vulnerab|password|secret key|threat actor|credentials|denial.of.service|\bCVE-|injection|\bDDoS\b|\b[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+\b',line):continue
        if line not in result:result.append(line)
    return result
def archive(root):
    docs=read(root/'sources.json')
    return {k:source(root,k,r) for k,r in docs.items() if 'digest' in r}
if __name__=='__main__':
    root=Path(sys.argv[1])
    for k,v in archive(root).items():print(k,len(v),sum(map(len,v)),v[0][:57] if v else '')
