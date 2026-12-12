import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc import *
def R(item,argv,**k): return run(item,argv,show=False,**k)
def V(name,ok,detail=''): print(('PASS ' if ok else 'FAIL ')+name+'  '+str(detail)[:260],flush=True)
def find(o,txid):
    if isinstance(o,dict):
        if o.get('txid')==txid: return o
        for v in o.values():
            r=find(v,txid)
            if r: return r
    elif isinstance(o,list):
        for v in o:
            r=find(v,txid)
            if r: return r
def expiry(item,txid):
    a=R(None,['getoffers','USD','true','false']); d=j(a[1]); o=find(d,txid)
    def be(x):
        if isinstance(x,dict):
            if 'blockexpiry' in x: return x['blockexpiry']
            for v in x.values():
                r=be(v)
                if r is not None: return r
    b=be(o) if o else None
    if b is None:
        # the entry that holds the txid may be a sibling of blockexpiry: search parents
        def par(x):
            if isinstance(x,dict):
                if find(x,txid) and 'blockexpiry' in json.dumps(x)[:4000]:
                    for v in x.values():
                        r=par(v)
                        if r is not None: return r
                    import re; m=re.search(r'"blockexpiry": ?(\d+)',json.dumps(x)); return int(m.group(1)) if m else None
            elif isinstance(x,list):
                for v in x:
                    r=par(v)
                    if r is not None: return r
        b=par(d)
    note(item,f'getoffers USD true false -> the entry for {txid[:16]}… has "blockexpiry": {b}\n'); return b
mem=lambda: set(j(R(None,['getrawmempool'])[1]))
# ---- 2.2
it='2.2-makeoffer-expiryheight'; note(it,'# 2.2 makeoffer silently ignores an expiryheight at or below the default\n')
h1=height(); note(it,f'\n## expiryheight 1000 (far in the past), chain height {h1}\n')
a=R(it,['makeoffer',SB,json.dumps({"changeaddress":SB,"expiryheight":1000,"offer":{"currency":"VRSCTEST","amount":0.01},"for":{"address":SB,"currency":"USD","amount":0.01}})],maxlen=400)
d1=j(a[1]) if a[0]==0 else {}; V('2.2 past expiryheight accepted without a warning',a[0]==0 and 'txid' in d1,a[1].replace('\n',' ')[:160])
V('3.19 makeoffer result keys',set(d1.keys())>={'txid','postingfee','oprettxid'},sorted(d1.keys()))
note('3-help-text-mismatches',f'\n## 3.19 makeoffer result keys\nSee 2.2-makeoffer-expiryheight.txt: a sent offer returned the keys {sorted(d1.keys())}; with returntx true (2.5-makeoffer-returntx.txt) the keys are signstatus and hex.\n')
h2=height(); note(it,f'\n## expiryheight {h2+200} (tip + 200), chain height {h2}\n')
a=R(it,['makeoffer',R3,json.dumps({"changeaddress":R3,"expiryheight":h2+200,"offer":{"currency":"VRSCTEST","amount":0.5},"for":{"address":R3,"currency":"USD","amount":0.5}})],maxlen=400)
d2=j(a[1]) if a[0]==0 else {}; V('second offer made',a[0]==0 and 'txid' in d2,a[1].replace('\n',' ')[:160])
wait_block(1); note(it,f'\n## After the next block (height {height()})\n')
e1=expiry(it,d1['txid']); e2=expiry(it,d2['txid'])
V('2.2 offer with expiryheight 1000 expires about 20 blocks after the call',e1 is not None and h1+15<=e1<=h1+25,(h1,e1))
V('2.2 offer with tip+200 keeps that height',e2==h2+200,(h2+200,e2))
# ---- 3.11 and the takeoffer half of 2.5
it='2.5-makeoffer-returntx'; note(it,'# 2.5 makeoffer with returntx true still broadcasts a transaction (takeoffer does not)\n')
note(it,'\n## takeoffer with returntx true: nothing is broadcast\n')
take={"txid":d2['txid'],"changeaddress":SB,"deliver":{"currency":"USD","amount":0.5},"accept":{"address":SB,"currency":"VRSCTEST","amount":0.5}}
m0=mem(); a=R(it,['takeoffer',SB,json.dumps(take),'true'],maxlen=300); dt=j(a[1]) if a[0]==0 else {}
V('3.11 takeoffer returntx keys are fee and tx (not hextx)',a[0]==0 and 'tx' in dt and 'hextx' not in dt,sorted(dt.keys()) or a[1].replace('\n',' ')[:200])
if a[0]==0:
    tx=dt['tx']; txid=tx.get('txid') if isinstance(tx,dict) else j(R(None,['decoderawtransaction',tx])[1])['txid']
    inmem=txid in mem(); V('takeoffer returntx: returned transaction is not in the mempool',not inmem,txid[:16])
    note(it,f'Keys returned: {sorted(dt.keys())}. The returned transaction ({txid[:16]}…) is in the mempool afterwards: {inmem}\n')
note(it,'\n## takeoffer sent\n'); a=R(it,['takeoffer',SB,json.dumps(take)],maxlen=300); dt2=j(a[1]) if a[0]==0 else {}
V('3.11 takeoffer sent keys are fee and txid',a[0]==0 and set(dt2.keys())=={'fee','txid'},sorted(dt2.keys()) or a[1].replace('\n',' ')[:200])
note('3-help-text-mismatches',f'\n## 3.11 takeoffer result keys\nSee 2.5-makeoffer-returntx.txt: with returntx true the keys were {sorted(dt.keys())}; when sent, {sorted(dt2.keys())}. The help names "hextx".\n')
# ---- 2.5
# makeoffer and takeoffer send straight to the mempool; give the wallet time to see the takeoffer's spend
import time; time.sleep(30)
note(it,'\n## makeoffer with returntx true (30 s after the takeoffer)\n')
a=R(it,['makeoffer',SB,json.dumps({"changeaddress":SB,"offer":{"currency":"VRSCTEST","amount":0.02},"for":{"address":SB,"currency":"USD","amount":0.02}}),'true'],maxlen=300); dm=j(a[1]) if a[0]==0 else {}
V('2.5 makeoffer returntx returns signstatus and hex',a[0]==0 and 'hex' in dm,sorted(dm.keys()) or a[1].replace('\n',' ')[:200])
if a[0]==0:
    d=j(R(None,['decoderawtransaction',dm['hex']])[1]); src=d['vin'][0]['txid']; m=mem(); inmem=src in m
    V('2.5 the funding transaction it spends was broadcast',inmem,src)
    note(it,f'Keys returned: {sorted(dm.keys())}. The returned offer transaction spends output {d["vin"][0]["vout"]} of {src}.\ngetrawmempool right after the call contains {src}: {inmem}\n')
    if inmem:
        t=j(R(it,['getrawtransaction',src,'1'],maxlen=10)[1]); outs=[(v['value'],v['scriptPubKey'].get('addresses')) for v in t['vout']]
        note(it,f'That transaction (unconfirmed) has outputs: {outs}\n')
        wait_block(2); t=j(R(None,['getrawtransaction',src,'1'])[1]); note(it,f'Two blocks later it has {t.get("confirmations",0)} confirmation(s); the offer itself was never posted.\n'); V('2.5 funding transaction confirmed',t.get('confirmations',0)>0,t.get('confirmations'))
print('FLOW D DONE',flush=True)
