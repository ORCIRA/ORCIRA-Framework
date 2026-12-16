"""A new reader sees disputed propositions and active exhibits only."""
from series import *
from collections import Counter,defaultdict

def reread(root):
    raw=load(root/'scored.json')
    ps=load(root/'packets.json')
    HERE=loc(root)[0]
    ids=list(range(stage(root)-24,stage(root)+1))
    rr=raw['review']
    private={}
    pages={}
    for (n,i,j),labels in rr['counterclaims']:
        p=ps[n-376]
        tag=pin([n,i,j,'evidence'])[:9]
        assert tag not in private and n in rr['holds']
        private[tag]=(n,i,j)
        pages[tag]=tag+' / '+p['org']+' / '+p['day']+' '+p['interval']+' UTC / '+p['claims'][j]['text']+'\n'+'\n'.join(
            k+' '+v for k,v in f.active(p,i).items())
    folder=root/'Tie'
    save(folder/'records.txt',('\n\n'.join(pages[k]for k in sorted(pages))+'\n').encode())
    if not (folder/'calls.txt').exists():print('disputed positions',len(pages));return
    decisions={};out=[];delta=defaultdict(Counter)
    for line in (folder/'calls.txt').read_text().splitlines():
        tag,v,note=map(str.strip,line.split('|'))
        assert tag not in decisions and v in ('x','y','n','u') and note
        decisions[tag]=[v,note]
        n,i,j=private[tag]
        key=ps[n-376]['claims'][j]['key'][i]['answer']
        out.append(dict(case=ids[n-376],stage=i,question=j+1,locked=key,independent=v))
        if v!='x':
            for a,g in rr['grades'][str(n)].items():
                mark=g[i][2][j]
                delta[a]['supported']+=int(mark==v.upper())-int(mark==key.upper())
                delta[a]['correct']+=int(mark.lower()==v)-int(mark.lower()==key)
    assert set(decisions)==set(private)
    save(HERE/'data/disputes.json',dict(receipt=pin(decisions),reviews=out,diagnostic_changes=delta))
    print('reviews',len(out),Counter('matches key' if e['independent']==e['locked'] else e['independent']for e in out))
    print('sensitivity',dict(delta))

if __name__=='__main__':reread(Path(sys.argv[1]))
