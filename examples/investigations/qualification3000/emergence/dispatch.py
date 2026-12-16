from links import *
from start import before,close

def release_cases(root,*args):
    cases=authored(root,True)
    reading(root,cases,True)
    inspect_material(root,cases,True)
    rows,pairs,codes=identities7(root,cases,*args,True)
    print('proposed',len(cases),'claims',Counter(q['opening'] for case in cases.values() for q in case['claims']),
          'exhibits',sum(len(case['sources']) for case in cases.values()),'comparisons',len(pairs))

def release_links(root,*args):
    flags,earlier,cross,totals=link_review(root,authored(root),args,True)
    pair_material(root,cross,True)
    print(totals)

def release_disputes(root):disputes(root,authored(root),True)
def compare(root):print('matched plans',len(mappings(root,True)))

if __name__=='__main__':
    os.umask(0o077)
    procedures={'evidence':release_cases,'links':release_links,'disputes':release_disputes,'mapping':compare}
    procedures[sys.argv[1]](*map(Path,sys.argv[2:]))
