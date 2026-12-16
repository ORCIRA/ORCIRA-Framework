"""Optional source inventory. Only match official, publicly linked notice files."""
from html.parser import HTMLParser
from collections import defaultdict
import json
import csv
import subprocess
import sys
import time
import re
from pathlib import Path
from shortlist import norm,parse,PINS,require,digest

ROOT='https://www.atg.wa.gov/data-breach-notifications'


class Index(HTMLParser):
    def __init__(self):
        super().__init__()
        self.row=None
        self.records=[]
        self.pages=set()
        self.title=False

    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        href=attrs.get('href','')
        if tag=='a' and re.fullmatch(r'\?page=\d+',href):
            self.pages.add(int(href.split('=')[1]))
        if tag=='tr':
            self.row={'title':'','report':None,'start':None}
            self.col=None
        if self.row is None:
            return
        if tag=='td':
            classes=attrs.get('class','').split()
            self.col=next((k for k in ['report','start'] if 'views-field-field-'+k+'-date' in classes),None)
        if tag=='time' and self.col:
            self.row[self.col]=parse(attrs.get('datetime'))
        if tag=='a' and re.fullmatch(r'https://agportal-s3bucket[.]s3[.]amazonaws[.]com/databreach/Breach[A-Z]\d+[.]pdf',href,re.I):
            self.title=True
            self.row['url']=href

    def handle_endtag(self,tag):
        if tag=='a':
            self.title=False
        if tag=='tr' and self.row:
            if 'url' in self.row:
                self.records.append(self.row)
            self.row=None

    def handle_data(self,data):
        if self.title and self.row:
            self.row['title']+=data


def load(directory):
    directory.mkdir(exist_ok=True)
    pages={0}
    index=defaultdict(set)
    seen=set()
    while pages-seen:
        i=min(pages-seen)
        require(i<=70,'Unexpected pagination')
        p=directory/f'{i}.html'
        if not p.exists():
            time.sleep(1)
            url=ROOT+('?page='+str(i) if i else '')
            b=subprocess.check_output(['curl','--proto','=https','--proto-redir','=https',
                '-fsSL','--max-time','30','--max-filesize','5000000','--retry','2',url])
            p.write_bytes(b)
        page=Index()
        page.feed(p.read_text())
        require(page.records,'No recognizable notice links on page '+str(i))
        seen.add(i)
        pages.update(page.pages)
        for r in page.records:
            index[norm(r['title']),r['report'],r['start']].add(r['url'])
    return index,len(seen)


def match(root,lookup,count):
    require(digest(root/'wa.json')==PINS['wa.json'],'Wrong edition')
    wa=json.loads((root/'wa.json').read_text())
    with (root/'review-map.csv').open() as f:
        order=list(csv.DictReader(f))
    selected={}
    ambiguity=0
    for record in order:
        w=wa[int(record['WA_record'])-1]
        hits=lookup.get((norm(w['name']),parse(w['datesubmitted']),parse(w['datestart'])),set())
        if len(hits)>1:
            ambiguity+=1
        selected[record['commitment']]=next(iter(hits)) if len(hits)==1 else None
    require(len(selected)==len(order)==100,'Wrong queue size')
    matches=sum(bool(u) for u in selected.values())
    print(dict(pages=count,matched=matches,ambiguous=ambiguity,missing=len(order)-matches-ambiguity))
    (root/'notice-index.json').write_text(json.dumps(selected,indent=2)+'\n')


if __name__=='__main__':
    root=Path(sys.argv[1])
    match(root,*load(root/'directory'))
