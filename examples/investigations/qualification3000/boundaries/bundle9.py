"""Extend the previously locked positive export list only for the supplemental comparison."""
import release9
from comparison9 import *
if __name__=='__main__':
    *archives,extra,out,zpath=map(Path,sys.argv[1:])
    check()
    require(aggregate(archives[0],extra)==read(STUDY/'data/citations.json'),'comparison')
    release9.PYTHON.extend(['citation','comparison9','bundle9'])
    release9.DATA.append('citations')
    release9.PINS.append('supplement')
    words=set()
    for file in extra.glob('C?/votes.txt'):
        for line in file.read_text().splitlines():
            if line.strip():words.add(line.split('|')[-1].strip().casefold())
    release9.previous.scan(release9.inputs(),words)
    release9.release(*archives,out,zpath)
