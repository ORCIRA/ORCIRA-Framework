"""Reproduce the parent receiver with only the new graph pin and the statement check."""
import sys
from author import HERE,PARENT,generate
DIGEST='4175fe827cc705336862a7dcf319a5845e5ff1679154f77037533f71f1b151f3'
def run(write):
    if generate()!=DIGEST:raise ValueError('candidate digest')
    for key in ['routing','fixtures','evidence','eligibility','validate']:
        src=HERE.parent/'v11'/(key+'.mjs')
        text=src.read_text().replace('draft.11','draft.15').replace(PARENT,DIGEST).replace("'./measures.mjs'","'../v11/measures.mjs'")
        if key=='evidence':
            text="import {checkStatement} from './statement.mjs';\n"+text.replace('  const verify=measures.',"  if(key==='statement')return checkStatement(answer,b,window,facts,refs);\n  const verify=measures.")
        p=HERE/src.name
        if write:p.write_text(text)
        if p.read_text()!=text:raise ValueError('receiver drift '+key)
if __name__=='__main__':run('--write' in sys.argv)
