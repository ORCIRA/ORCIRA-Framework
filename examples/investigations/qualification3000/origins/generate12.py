"""Specialize the checksum-pinned procedures. Verify generated sources on every replay."""
from commission12 import *
def generate(issue=False):
    def write(name,s):
        if issue:
            with (HOME/name).open('x') as f:f.write(s)
        require((HOME/name).read_text()==s,name+' drift')
    def prior(n):
        return (C11/n).read_text()
    def replace(s,changes):
        for x,y in changes:
            require(x in s,'replacement missing '+x[:24])
            s=s.replace(x,y)
        return s
    seg=prior('lineage11.py')
    seg=seg[seg.index('def texts('):seg.index("if __name__")]
    seg=replace(seg,[('792','892'),('11-blind','12-blind'),('[[11,i,j]','[[12,i,j]'),('def review_pairs','def full_review')])
    write('compare12.py','from intake12 import *\nfrom collections import defaultdict\n\n'+seg)
    s=prior('score11.py')
    s=s[s.index('"""'):s.index("if __name__")]
    s=replace(s,[('from frozen import verify_opening','from intake12 import *'),
        ('from lineage11 import review_pairs,collision\nfrom delta import screen','from compare12 import collision\nfrom links12 import combined'),
        (s[s.index('    verify_opening(root)'):s.index("    lock(root/'overlap.json'")],
            "    excluded,reopened,identity,views,check,review_log=combined(root,cases,args,issue)\n"),
        ("        if k in concern:flags[k].add('late_nomination_concern')\n",''),
        ("'11","'12"),('prior=85-','prior=92-'),('remaining=415-','remaining=408-'),
        ('delta=extra_votes,',''),('issue and name!="delta"','issue')])
    write('score12.py',s)
    s=prior('carry11.py')
    write('carry12.py',replace(s[s.index('"""'):s.index("if __name__")],[('from frozen import verify_opening','from intake12 import *'),
        ('from lineage11 import history','from intake12 import history'),('wave==11','wave==12'),('wave<11','wave<12')]))
    s=prior('public11.py')
    write('public12.py',replace(s[s.index('"""'):s.index("if __name__")],[('from early import HERE','from intake12 import HERE'),("a['prior']==85","a['prior']==92"),('792*m','892*m')]))
    s=prior('recount11.mjs')
    write('recount12.mjs',replace(s[s.index('/*'):],[('../../boundaries/data/carry.json','../../continuity/data/carry.json')]))
    s=prior('selection11.py')
    write('selection12.py',replace(s,[('from audit11 import DATA,read,require,lock,align,Path,sys,os','from intake12 import *\nfrom scores import align\nDATA=HOME/"data"'),('from score11 import alerts,commit','from score12 import alerts,commit'),('11-block','12-block'),("    e=read(data/'extra.json')['blocks']","    e=read(data/'counts.json')['frames']['lower']"),("e['survived']['lower']+e['did_not']['lower']","e['cases']"),("e['survived']['lower']","e.get('accepted',0)")]))
if __name__=='__main__':generate(sys.argv[1:]==['write'])
