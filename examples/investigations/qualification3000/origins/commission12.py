from pathlib import Path
import sys,os
HOME=Path(__file__).resolve().parent
C11=HOME.parent/'continuity'
sys.path.insert(0,str(C11))
import start
from start import LETTERS,send,read,require,lock,commit,digest
start.HERE=HOME

def author(root,issue):
    start.start(root,issue)

if __name__=='__main__':
    os.umask(0o077)
    author(Path(sys.argv[1]),True)
