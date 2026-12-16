"""Rebuild the pinned receiver with the same evidence and validation rules."""
import sys
from author import HERE,PARENT,generate
DIGEST='48b3727f506ddb65cec735f13855cb3b2a91fdc933a8744863e3388d1189ecfe'
def run(write):
    if generate()!=DIGEST:raise ValueError('candidate digest')
    for key in ('routing','fixtures','evidence','eligibility','validate'):
        src=HERE.parent/'v16'/(key+'.mjs')
        text=src.read_text().replace('draft.16','draft.17').replace(PARENT,DIGEST).replace("'./statement.mjs'","'../v15/statement.mjs'")
        p=HERE/src.name
        if write:p.write_text(text)
        if p.read_text()!=text:raise ValueError('receiver drift '+key)
if __name__=='__main__':run('--write' in sys.argv)
