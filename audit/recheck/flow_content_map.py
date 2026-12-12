import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc import *
import random
def R(item,argv,**k): return run(item,argv,show=False,**k)
def V(name,ok,detail=''): print(('PASS ' if ok else 'FAIL ')+name+'  '+str(detail)[:260],flush=True)
ID='wikiaudit@'; RM='i5Zkx5Z7tEfh42xtKfwbJ5LgEWE9rEgpFY'
it='4-content-map-and-removal'
note(it,'# 4. updateidentity and the content map: replacement on every update, and the removal forms\n\nTest identity: wikiaudit@ (VRSCTEST). Two fresh keys are used so that earlier test data does not get in the way.\n')
tag=random.randint(10000,99999)
KA=j(R(it,['getvdxfid',f'wikirecheck.a{tag}'],maxlen=300)[1])['vdxfid']; KB=j(R(it,['getvdxfid',f'wikirecheck.b{tag}'],maxlen=300)[1])['vdxfid']
v1='66697273742076616c7565'; v2='7365636f6e642076616c7565'; v3='74686972642076616c7565'; v4='666f757274682076616c7565'
H2=j(R(it,['signdata',json.dumps({"address":ID,"messagehex":v2,"hashtype":"blake2b"})],maxlen=500)[1])['hash']
note(it,f'KA = {KA}\nKB = {KB}\nvaluehash for {v2} (the "hash" field above) = {H2}\n')
def upd(label,obj):
    before=ident(ID)['txid']; note(it,f'\n## {label}\n')
    rc_,out,ev=R(it,['updateidentity',json.dumps(dict(name='wikiaudit',**obj)),'false','false','0',SB],maxlen=200)
    if rc_!=0: V(label+' (send)',False,out.replace('\n',' ')); raise SystemExit(1)
    s=wait_ident(ID,before); note(it,f'Confirmed in block {s["height"]}.\n'); return s
def content(key,keep=False):
    a=R(it,['getidentitycontent',ID,'0','0','false','0',key]+(['true'] if keep else []),maxlen=900)
    d=j(a[1]); cm=d['identity'].get('contentmultimap',{})
    vals=cm.get(key,[]); note(it,f'-> values under {key}'+(' (keepdeleted true)' if keep else '')+f': {json.dumps(vals)}\n'); return vals
def rm(action,**kw): return {"contentmultimap":{RM:[{RM:dict(version=1,action=action,**kw)}]}}
s=upd('Step 1: write one value under KA and one under KB',{"contentmultimap":{KA:[v1],KB:[v2]}})
V('step1 current map has both keys',set(s['cmm'].keys())=={KA,KB},list(s['cmm'].keys()))
s=upd('Step 2: update with {"name": ...} only',{})
c=content(KA); V('step2 current map is empty after a name-only update, history still has the value',s['cmm']=={} and c==[v1],(s['cmm'],c))
note(it,f'getidentity after step 2: "contentmultimap": {json.dumps(s["cmm"])}\n')
s=upd('Step 3: write the same value under KB a second time',{"contentmultimap":{KB:[v2]}})
c=content(KB); V('step3 two equal values under KB',c==[v2,v2],c)
s=upd('Step 4: removal action 3 (remove all values of a key) for KA',rm(3,entrykey=KA))
c=content(KA); ck=content(KA,True); V('action 3: key gone, keepdeleted shows it',c==[] and v1 in ck,(c,ck))
s=upd('Step 5: removal action 1 (remove one value) for KB with valuehash',rm(1,entrykey=KB,valuehash=H2))
c=content(KB); V('action 1: one of two equal values removed',c==[v2],c)
s=upd('Step 6: write the value under KB again, and a new value under KA',{"contentmultimap":{KB:[v2],KA:[v3]}})
c=content(KB); V('step6 two equal values again',c==[v2,v2],c)
s=upd('Step 7: removal action 2 (remove all equal values) for KB with valuehash',rm(2,entrykey=KB,valuehash=H2))
c=content(KB); V('action 2: both equal values removed',c==[],c)
ca=content(KA); V('KA value from step 6 still there before action 4',ca==[v3],ca)
s=upd('Step 8: removal action 4 (clear everything)',rm(4))
ca=content(KA); V('action 4: earlier values gone',ca==[],ca)
s=upd('Step 9: write a value under KA after the clear',{"contentmultimap":{KA:[v4]}})
ca=content(KA); ck=content(KA,True); V('after action 4: only the new value shown; keepdeleted shows all',ca==[v4] and set([v1,v3,v4])<=set(ck),(ca,ck))
print('FLOW A DONE',flush=True)
