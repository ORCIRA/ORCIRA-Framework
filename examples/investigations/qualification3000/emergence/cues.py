"""Exploratory wording and ordering checks, run only after inspecting the aggregate mix.
These checks must never control inclusion, change a key or train a graph selector.
"""
from panels7 import *
import unicodedata
from fractions import Fraction

def words(s):
    return set(re.findall(r"[^\W_]+",unicodedata.normalize('NFKC',s).casefold()))

def overlap(s,alert):
    tokens=words(s)
    return Fraction(len(tokens & alert),max(len(tokens),1))

def diagnostics(root):
    cases=authored(root)
    matches=inspect_material(root,cases,False)
    signals=sum(a['signals']==matches[1][k]['signals'] for k,a in matches[0].items())
    counts=defaultdict(Counter)
    guesses=defaultdict(list)
    for k,p in cases.items():
        claims=p['claims']
        later={j for j,q in enumerate(claims) if q['opening']=='e'}
        require(len(later)==1,'exploratory single-question check only')
        alert=words(p['alert']+' '+p['org']+' '+p['interval']+' '+p['day'])
        text=[q['text'] for q in claims]
        options={'least_overlap':[overlap(t,alert) for t in text],
                 'most_words':[-len(t.split()) for t in text],
                 'fewest_words':[len(t.split()) for t in text],
                 'uniform':[0 for _ in text]}
        for name,scores in options.items():
            best={i for i,s in enumerate(scores) if s==min(scores)}
            potential=best&later
            counts[name].update(cases=1,ties=int(len(best)>1),unique_hits=int(len(best)==1 and best==later),
                               possible=int(bool(potential)))
            guesses[name].append(Fraction(len(potential),len(best)))
    for name,v in counts.items():v['expected_hits']=float(sum(guesses[name]))
    return dict(identical_signal_sets=signals,signals=len(matches[0]),single_late=len(cases),rules=counts)

def check(result):
    require(0<=result['identical_signal_sets']<=result['signals']==result['single_late']==100,'trigger count')
    for row in result['rules'].values():
        require(0<=row['unique_hits']<=row['expected_hits']<=row['possible']<=row['cases']==100,'guess count')
        require(row['unique_hits']+row['ties']<=100,'tie accounting')

if __name__=='__main__':
    file=STUDY/'data/cues.json'
    if len(sys.argv)>1:lock(file,diagnostics(Path(sys.argv[2])),sys.argv[1]=='seal')
    v=read(file)
    check(v)
    print(v)
