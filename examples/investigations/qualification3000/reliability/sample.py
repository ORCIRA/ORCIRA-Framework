from screen import *
def sample(root):
    assert sha((root/'sources.json').read_bytes())=='e8c6eb8442d2be3824aa07f5e24b1792a14801448f05a7e824a22d97e5927a5e'
    data=read(root/'sources.json')
    index=archive(root)
    prior=root.parent/'core-custody'
    earlier=(prior/'Independent/prior.txt').read_text()
    earlier+=''.join(f"recent {k} | {v['mechanism']} | {v['alert']}\n" for k,v in read(prior/'records.json').items())
    assert len(earlier.splitlines())==325
    summary=[];pool={}
    for k,rows in index.items():
        if k in ('S01','S06'):continue
        v=data[k];desc=' '.join(v['title'].split())[:135]
        if k=='P1589':rows=rows[8:]
        texts=[t for t in rows if re.search(r'(?i)incident|error|unavailable|outage|affected|capacity|recover|caus|impact|latency|increas|degrad|investigat|failed|failure|delayed|disrupt|uninten|delet',t) and not re.search('[ぁ-ヿ一-鿿가-힣]',t)]
        assert texts,k
        main=[t for t in texts if re.search(r'(?i)caus|contribut|led to|because|resulted|trigger|discovered|root|due to',t)]
        concrete=list(dict.fromkeys(texts[:2]+main[:3]+texts[-2:-1]))
        summary.append(k+' / '+v['date']+' / '+v['provider']+' / '+desc+'\n'+'\n'.join(t[:550]for t in concrete)[:1650])
        pool[k]=texts
    keep(root/'Independent/choices.txt','\n\n'.join(summary)+'\n')
    keep(root/'Independent/prior.txt',earlier)
    print(len(pool),'candidate reports')
    return pool
if __name__=='__main__':sample(Path(sys.argv[1]))
