"""Escalate material differences alone. Never replace the original readings."""
from evaluate import *
def packet_for(root,rows,blocks,folder):
    cases,private=panel(root,rows,blocks)
    out={};messages=[]
    for (n,i,j),others in private['counterclaims']:
        q=rows[n]['claims'][j];alias=pin([n,i,j,'dispute'])[:10]
        tags=sorted(set([q['key'][i]['answer']]+[x.lower() for x in others]))
        p=rows[n]
        messages.append('\n'.join([alias+' | '+','.join(tags)+' | '+p['day']+' UTC | '+q['text']]+[k+' '+v for k,v in f.active(p,i).items()]))
        out[alias]=[n,i,j,tags]
    if messages:
        save(root/(folder+'.json'),out)
        save(root/folder/'cases.txt',('\n\n'.join(messages)+'\n').encode())
    print(folder,len(out),len(private['changed_review']))
if __name__=='__main__':
    root=Path(sys.argv[1]);rows=setup(root)
    packet_for(root,rows,list(map(int,sys.argv[3:])),sys.argv[2])
