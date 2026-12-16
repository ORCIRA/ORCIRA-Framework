from material import *
def more(root,parts,name):
    origins={}
    for a in parts:
        for i,p in enumerate(produce(root,a),1):
            validate(p,i==1)
            origins[a+str(i)]=' / '.join((p['org'],p['mechanism'],p['alert']))
    assert len(origins)==5*len(parts)
    save(root/'Screen'/name,'\n'.join(k+' / '+t for k,t in origins.items())+'\n')
if __name__=='__main__':more(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
