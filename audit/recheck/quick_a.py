import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc import *
# ---- 1.3
note('1.3-getchaintxstats','# 1.3 The CLI cannot pass a number to getchaintxstats\n')
run('1.3-getchaintxstats',['getchaintxstats'])
run('1.3-getchaintxstats',['getchaintxstats','2016'])
# ---- 1.7
note('1.7-getsaplingtree','# 1.7 getsaplingtree ignores its height argument\n')
note('1.7-getsaplingtree',f'Chain height when run: {height()}\n')
for a in ([],['1000000'],['1000000,1000010,5'],['-1']):
    run('1.7-getsaplingtree',['getsaplingtree',*a],maxlen=500)
# ---- 2.3
note('2.3-primaryaddresses','# 2.3 An i-address in primaryaddresses is silently dropped (returntx true, nothing sent)\n')
for ms in (1,2):
    rc,out,ev=run('2.3-primaryaddresses',['updateidentity',json.dumps({"name":"wikiaudit3","primaryaddresses":[R3,"i6dSwHKEaoQPo8oX2pmKKanetUu5hrR8bn"],"minimumsignatures":ms}),'true','false','0',SB],maxlen=300)
    if rc==0:
        hx=j(out)['hex'] if out.strip().startswith('{') else out.strip()
        rc2,o2,_=run(None,['decoderawtransaction',hx],show=False)
        d=j(o2); idd=[v['scriptPubKey'].get('identityprimary') for v in d['vout'] if 'identityprimary' in v['scriptPubKey']]
        note('2.3-primaryaddresses',f'decoderawtransaction of that hex -> identity primaryaddresses: {idd[0]["primaryaddresses"] if idd else "?"}, minimumsignatures: {idd[0]["minimumsignatures"] if idd else "?"}\n')
        print('decoded primary:',idd[0]['primaryaddresses'] if idd else d['vout'][0]['scriptPubKey'].keys())
# ---- 2.6
note('2.6-contentmultimap-nonhex','# 2.6 A non-hex string inside a contentmultimap array is dropped without an error (returntx true)\n')
K='iDy1hqQUpNoQUCesinzADwqKnCM3hfVc8f'
for val in ('abcd',['Alice'],'Alice'):
    rc,out,ev=run('2.6-contentmultimap-nonhex',['updateidentity',json.dumps({"name":"wikiaudit","contentmultimap":{K:val}}),'true','false','0',SB],maxlen=300)
    if rc==0:
        hx=j(out)['hex'] if out.strip().startswith('{') else out.strip()
        d=j(run(None,['decoderawtransaction',hx],show=False)[1]); idd=[v['scriptPubKey'].get('identityprimary') for v in d['vout'] if 'identityprimary' in v['scriptPubKey']]
        note('2.6-contentmultimap-nonhex',f'decoderawtransaction of that hex -> contentmultimap: {json.dumps(idd[0].get("contentmultimap"))}\n'); print('decoded cmm:',idd[0].get('contentmultimap'))
