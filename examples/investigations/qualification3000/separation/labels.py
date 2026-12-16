from review import *

def supplemental(root,args,issue=False):
    opening,reserve,_=inventory(args)
    cases={**opening,**reserve}
    bank={}
    for group in 'RS':
        ids=sorted(cases,key=lambda k:commit([group,'allocate',k]))
        for i in range(4):
            lane=group+str(i)
            key,packet=render(lane,ids[i::4],cases)
            packet['FAMILY.md']=(HERE/'ORIGINAL.md').read_bytes()
            bank[lane]=key,packet
    return publish(root,bank,issue,'wording')


if __name__=='__main__':
    os.umask(0o077)
    root,*args=map(Path,sys.argv[1:])
    require((root/'boundary.json').exists(),'complete primary first')
    print([len(ids) for ids in supplemental(root,args,True).values()])
