from batch import *
from custody import take

def seal(root,kind,issue):
    group,n={'readers':('YZ',5),'judges':('JK',3)}[kind]
    roles=[g+str(i) for g in group for i in range(1,n+1)]
    result=take(root,roles)
    lock(root/(kind+'-opening.json'),result,issue)
    print(kind,'openings',len(result),commit(result))

if __name__=='__main__':
    os.umask(0o077)
    seal(Path(sys.argv[3]),sys.argv[2],sys.argv[1]=='seal')
