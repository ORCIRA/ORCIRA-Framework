from screen import *
def sample(root):
    old=root.parent/'core-disclosure'
    prior=(old/'Independent/prior.txt').read_text()
    earlier=json.loads((old/'records.json').read_text())
    prior+=''.join(f"previous {i} | {v['mechanism']} | {v['alert']}\n" for i,v in earlier.items())
    seen={json.loads(line)[0] for line in (old/'Independent/choices.txt').read_text().splitlines()}
    assert len(seen)==108 and len(prior.splitlines())==300
    src=old/'Selection/options.txt';dest=root/'Independent';dest.mkdir(exist_ok=True)
    options=[json.loads(line) for line in src.read_text().splitlines()]
    options.sort(key=lambda x:sha(('custody'+str(x[0])).encode()))
    selected=[];count=collections.Counter()
    for item in options:
        idx,date,label,medium,size,text=item
        if idx in seen or not text or len(text)<120 or len(set(text.split()))<18:continue
        if re.search(r'(?i)law enforcement|unapproved software|stol(en|e) (?:by|from) (?:an |a )?patient|card numbers|deceased|mental health|arrest|child|children|inmate|felony|addiction|credit card|police|fraud|illegal|\bSSNs?\b|drug|individual identified|cyber|photographs of|employee name and|[0-9]{6}|\bMr\.|\bMs\.',text):continue

        text=re.sub(r'(?i)\(CE\),.{1,95}?, (reported|notified|learned|received|discovered|determined|experienced|was|found|had|submitted|became|stated|provided|mailed|disclosed|identified|informed|sent|improperly|lost|posted|made|indicated)',r'(CE) \1',text)
        selected.append(json.dumps([idx,date,label,medium,size,text]))
        count[label,medium]+=1

    for filename,body in [('choices.txt','\n'.join(selected)+'\n'),('prior.txt',prior)]:
        p=dest/filename
        if not p.exists():p.write_text(body)
        assert p.read_text()==body
    print(len(selected),len(prior.splitlines()),len(count))
if __name__=='__main__':sample(Path(sys.argv[1]))
