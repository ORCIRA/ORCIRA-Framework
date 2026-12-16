"""Verify stored masked exports, then grade the independently returned responses."""
from project import design, materials
from observed import HERE, series, Counter, Path, json, re, require, sha, write_json, sys
from keycheck import reference


def parse(text, identifiers):
    expected = [(k,i) for k in identifiers for i in range(3)]
    out = {}
    for row in text.splitlines():
        token,phase,*r = [f.strip() for f in row.split('|')]
        key = token,int(phase)
        require(key not in out and len(r)==6,'repeated or malformed answer')
        for j in (0,3):
            require(r[j] in ('Y','N','U') and re.fullmatch('[A-HS]+',r[j+1]),'format')
            r[j+1]=''.join(sorted(r[j+1]))
        out[key] = r
    require(list(out)==expected,'missing or extra responses')
    return out


def flags(given,reference):
    correct = given[0]==reference[0]
    citations = given[1]==reference[1]
    current = correct and citations and given[2]==reference[2]
    return Counter(due=1, direct=int(correct), citations=int(citations), supported=int(current),
                   determinate=int(given[0]!='U'), unsupported=int(not current and given[0]!='U'),
                   unknown=int(reference[0]=='U'), gap=int(current and reference[0]=='U'))


def score(folder):
    root=folder/'readers'
    snapshot=json.loads((root/'sealed.json').read_bytes())
    raw=json.loads((root/'packets.json').read_bytes())
    days,_,series_data,info=series(folder)
    require(snapshot['archive']==info['receipts'] and raw==design(days,series_data),'selection or raw data drift')
    for name,fingerprint in snapshot['files'].items():
        require(sha((root/name).read_bytes())==fingerprint,'masked inputs changed')
    expected=reference(folder)
    results={}
    detail={}
    submissions=json.loads((root/'receipts.json').read_bytes())
    for reader in 'AB':
        target=root/reader
        exports=materials(raw,reader)
        require((target/'exports.txt').read_bytes()==exports and (target/'TASK.md').read_bytes()==(HERE/'TASK.md').read_bytes(),'reader inputs')
        file=target/'answers.txt'
        require(sha(file.read_bytes())==submissions[reader] and
                (root/'sealed.json').stat().st_mtime_ns<file.stat().st_mtime_ns<(root/'receipts.json').stat().st_mtime_ns,'receipt')
        out=parse(file.read_text(),re.findall(r'^Packet (\w+)$',exports.decode(),re.M))
        counts=Counter();stages=[Counter() for _ in range(3)]
        for k in expected:
            complete=True
            for s in range(3):
                row=out[k,s]
                gold=expected[k][s]
                for j in (0,3):
                    c=flags(row[j:j+3],gold[j:j+3])
                    counts.update(c);stages[s].update(c)
                    if s and j==0:
                        invalid=set(expected[k][s-1][1])-set(gold[1])
                        if s==2:invalid.add('G')
                        counts['stale']+=bool(invalid & set(row[1]))
                        counts['updated']+=c['supported']
                        if s==2:
                            stable=expected[k][0][0]==gold[0]
                            counts['renewed' if stable else 'changed']+=c['supported']
                    complete &= bool(c['supported'])
            counts.update(packets=1,complete=int(complete))
        results[reader]=dict(total=counts, phases=stages)
        detail[reader]=out
    agreement=Counter()
    for k,row in detail['A'].items():
        other=detail['B'][k]
        for j in (0,3):
            agreement.update(answers=1,direct=int(row[j]==other[j]),full=int(row[j:j+3]==other[j:j+3]))
    return dict(readers=results,agreement=agreement,packets=len(expected),
                matched_selection=len(expected),amended=sum(r['amended'] for r in raw),
                assignment=sha((root/'sealed.json').read_bytes()),submissions=sha((root/'receipts.json').read_bytes()))


if __name__=='__main__':
    write_json(Path(sys.argv[2]),score(Path(sys.argv[1])))
