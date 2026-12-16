"""Collect one terminal stage at a time. Never change an issued assignment."""
from links12 import *
from compare12 import views

def finish(root,args,mode):
    if mode=='views':views(root,*args)
    elif mode=='pairs':handout(root,args)
    elif mode=='second':route.nominations(root)
    elif mode=='mapping':print('mapped',len(route.mapping8(root,True)[0]))
    elif mode=='readers':
        route.seal(root,'readers',True)
        route.disputes8(root,stage9.authored(root),True)
    elif mode=='judges':route.seal(root,'judges',True)
    else:raise ValueError('unknown phase')

if __name__=='__main__':
    os.umask(0o077)
    root,*args=map(Path,sys.argv[2:])
    finish(root,args,sys.argv[1])
