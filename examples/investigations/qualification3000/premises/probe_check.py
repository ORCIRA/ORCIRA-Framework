from pathlib import Path
import json

def parse(path):
    out={}
    for pos,((code,labels),line) in enumerate(zip(json.loads((path/'sizes.json').read_bytes()),
            (path/'answers.txt').read_text().splitlines(),strict=True),1):
        tag,answer,sources,kind,yes,no,basis,more=map(str.strip,line.split('|'))
        support=''.join(sorted(sources))
        if not (tag==code and tag not in out and answer in list('ynuh') and kind in list('DLCSRXWO')
            and len(set(support))==len(support)>0 and (set(support)<=set(labels) or (support=='-' and answer in 'uh'))
            and all(14<=len(x)<=300 for x in [yes,no,basis]) and yes!=no
            and (14<=len(more)<=300 if answer in 'uh' else more=='-')):
            raise ValueError('check position '+str(pos))
        out[tag]=dict(answer=answer,sources=support,kind=kind,yes=yes,no=no,basis=basis,more=more)
    if not out:raise ValueError('empty')
    return out
if __name__=='__main__':print('tests',len(parse(Path.cwd())))
