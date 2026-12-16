"""Release review material only for complete blocks. Replays original investigator output."""
from session import *
def ready(root,rows):
    status(root,rows)
    reviewed=[]
    for b in BLOCKS:
        folder=root/f'R{b}'
        if not (folder/'review.txt').exists():continue
        sensitivity.project(root,rows,b)
        if (folder/'grades.txt').exists() and len((folder/'grades.txt').read_text().splitlines())==35:
            reviewed.append(b)
    if reviewed:
        cases,details=panel(root,rows,reviewed)
        print('reviewed',len(cases),'holds',details['holds'],'changed flags',len(details['changed_review']),'disputes',details['counterclaims'])
    print('plans reviewed',sum(len(p.read_text().splitlines()) for p in root.glob('Assess*/marks.txt')))
if __name__=='__main__':
    root=Path(sys.argv[1])
    ready(root,setup(root))
