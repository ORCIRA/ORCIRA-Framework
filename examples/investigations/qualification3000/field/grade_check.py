from pathlib import Path
import json
def parse(folder):
    spec=json.loads((folder/'sizes.json').read_bytes())
    rows=(folder/'grades.txt').read_text().splitlines()
    if len(rows)!=len(spec):raise ValueError('expected '+str(len(spec))+' lines, got '+str(len(rows)))
    out={};plans={}
    for pos,(line,(tag,case,n,ids,firm)) in enumerate(zip(rows,spec),1):
        def check(ok,why):
            if not ok:raise ValueError('line '+str(pos)+' '+why)
        bits=list(map(str.strip,line.split('|')))
        check(len(bits)==9,'expected nine fields')
        code,x,y,z,*flags,note=bits
        check(code==tag and code not in out,'ID or order')
        check(len(x)==len(y)==len(z)==n and set(x+y)<=set('01') and set(z)<=set('YNUynu-'),'coverage or verdicts')
        check(plans.setdefault(case,(x,y))==(x,y),'preserve both plans')
        groups=[]
        for word in flags:
            nums=[] if word=='-' else list(map(int,word.split(',')))
            check(len(set(nums))==len(nums) and set(nums)<=set(ids),'finding numbers')
            groups.append(nums)
        check(set(groups[0])<=set(firm),'only definite claims in field five')
        check(set(groups[0])<=set(groups[3]),'unsupported claims must also be in field eight')
        check(note and len(note)<=300 and (note!='-' or not any(groups) and set(z)<=set('YNU')),'exception note needed')
        out[code]=(x,y,z,*groups,note)
    return out
if __name__=='__main__':print('Exports',len(parse(Path.cwd())))
