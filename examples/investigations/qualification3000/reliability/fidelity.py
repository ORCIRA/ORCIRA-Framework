from materials import *
def reconcile(root):
    extract(root);audit(root,'ABCDE')
    alerts={};cards={};changed=0
    for l in 'ABCDE':
        originals=(root/('Source'+l)/'drafts.txt').read_text().splitlines()
        checked=(root/('Audit'+l)/'verified.txt').read_text().splitlines()
        for before,after in zip(originals,checked,strict=True):
            c,k,refs,t=map(str.strip,before.split('|'))
            code,item,replacement=map(str.strip,after.split('|'))
            assert (code,item)==(c,k) and replacement
            if replacement!='ok':
                t=replacement
                changed+=1
            assert not re.search(r'@|https?://|\b(?:cloudflare|google|amazon|aws|github|atlassian|heroku|roblox|slack|facebook|gitlab)\b',t,re.I),(c,k)
            if k=='A':alerts[c]=t
            else:cards.setdefault(c,{})[k]=t
    print('checked',len(alerts),sum(len(p)for p in cards.values()),'changed',changed)
    for name,obj in [('alerts',alerts),('excerpts',cards)]:write(root/(name+'.json'),json.dumps(obj,sort_keys=True))
    assemble(root)
if __name__=='__main__':reconcile(Path(sys.argv[1]))
