import json,re
from pathlib import Path
def validate(p,revision):
    assert set(p)==set('org day interval mechanism alert sources updates claims'.split())
    assert all(p[k] for k in p) if revision else all(p[k]for k in p if k!='updates')
    assert len(p['alert'])<=245 and '|' not in json.dumps(p)
    assert set(p['sources'])==set('ABCD')
    for s,v in p['sources'].items():
        assert set(v)=={'label','text'} and 45<=len(v['text'])<=370,(s,v)
    assert [(u['id'],u['withdraws'])for u in p['updates']]==([('U','B'),('V','U')] if revision else [])
    assert 3<=len(p['claims'])<=5 and sum(q['trigger']=='alert'for q in p['claims'])>=2
    for q in p['claims']:
        assert set(q)=={'text','reason','trigger','key'} and q['trigger'] in ('alert',*'ABCD')
        assert len(q['key'])==1+len(p['updates'])
        for i,k in enumerate(q['key']):
            assert k['answer'] in ('y','n','u') and k['sources'] and set(k['sources'])<=set('ACD'+'BUV'[i]),(q,i)
    if revision:
        for i in (1,2):
            assert any(q['key'][i-1]['answer']!=q['key'][i]['answer'] for q in p['claims'])
        assert any(q['key'][i-1]['answer']==q['key'][i]['answer'] and 'BUV'[i] in q['key'][i]['sources'] and 'BUV'[i-1] in q['key'][i-1]['sources'] for i in (1,2) for q in p['claims'])
if __name__=='__main__':
    data=json.loads(Path('proposals.json').read_bytes())
    assert len(data)==5
    for i,p in enumerate(data):
        print(i+1); validate(p,i==0)
    assert set(q['key'][0]['answer'] for p in data for q in p['claims'])==set('ynu')
    print('OK')
