"""Rebuild the pinned receiver with the same evidence and validation rules."""
import sys
from author import HERE,PARENT,generate
DIGEST='8f0254155b13001ca0082efe0b704dc9fdc54c2c763fbeaeec47714c4d39d04a'
def run(write):
    if generate()!=DIGEST:raise ValueError('candidate digest')
    for key in ('routing','fixtures','evidence','eligibility','validate'):
        src=HERE.parent/'v15'/(key+'.mjs')
        text=src.read_text().replace('draft.15','draft.16').replace(PARENT,DIGEST).replace("'./statement.mjs'","'../v15/statement.mjs'")
        p=HERE/src.name
        if write:p.write_text(text)
        if p.read_text()!=text:raise ValueError('receiver drift '+key)
if __name__=='__main__':run('--write' in sys.argv)
