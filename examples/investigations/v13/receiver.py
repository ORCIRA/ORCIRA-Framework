"""Use the same reference receiver with a new version and digest. Compare all other bytes."""
from pathlib import Path
import sys
from author import PARENT,HERE
from opening import DIGEST
def verify(write=False):
    for filename in ('validate','evidence','routing','eligibility','fixtures'):
        old=HERE.parent/'v11'/(filename+'.mjs')
        data=old.read_text().replace('draft.11','draft.13').replace(PARENT,DIGEST).replace("'./measures.mjs'","'../v11/measures.mjs'")
        new=HERE/old.name
        if write:new.write_text(data)
        if new.read_text()!=data:raise ValueError('unexpected receiver change in '+filename)
if __name__=='__main__':verify('--write' in sys.argv)
