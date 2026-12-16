from pathlib import Path
import sys,os
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'boundaries'
sys.path.insert(0,str(PREV))
import batch
from batch import BASE,LETTERS,commit,require,send,read,store,digest,lock

def start(d,issue):
    batch.pins()
    for pin in HERE.glob('*.sha256'):
        for line in pin.read_text().splitlines():
            h,n=line.split('  ')
            require(digest(HERE/n)==h,'method drift '+n)
    seq=(HERE/'themes.txt').read_text().splitlines()
    require(''.join(x[0] for x in seq)==LETTERS,'theme count')
    for row in seq:
        send(d/row[0],{'assignment.txt':row+'\n','SPECIAL.md':(HERE/'SPECIAL.md').read_text(),
            **{n:(BASE/n).read_text() for n in ('ALERT.md','alert.py')}},issue)
if __name__=='__main__':
    os.umask(0o077)
    start(Path(sys.argv[1]),True)
