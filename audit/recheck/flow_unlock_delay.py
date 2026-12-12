import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc import *
def R(item,argv,**k): return run(item,argv,show=False,**k)
def V(name,ok,detail=''): print(('PASS ' if ok else 'FAIL ')+name+'  '+str(detail)[:260],flush=True)
ID='wikiauditnosrc@'; it='4-timelock-unlock-delay'
note(it,'# 4. An unlock request waits the delay plus the transaction expiry window\n\nTest identity: wikiauditnosrc@ (VRSCTEST, 2-of-3 multisig, all keys in the test wallet), holding about 1 VRSCTEST.\n')
def step(label,argv):
    before=ident(ID)['txid']; note(it,f'\n## {label}\n'); rc_,out,ev=R(it,argv,maxlen=300)
    if rc_!=0: return None,out
    s=wait_ident(ID,before); note(it,f'Confirmed in block {s["height"]}. getidentity: flags {s["flags"]}, timelock {s["timelock"]}\n'); return s,out
def send(label):
    note(it,f'\n## {label} (chain height {height()})\n'); rc_,out,ev=R(it,['sendcurrency',ID,json.dumps([{"address":SB,"amount":0.02}])],maxlen=300)
    if rc_==0 and out.strip().startswith('opid'): return opstatus(it,out.strip().split('\n')[-1])[1]
    return out
s0=ident(ID); V('start: not locked',s0['flags']==0,(s0['flags'],s0['timelock']))
s,o=step('Lock with a delay of 3 blocks',['setidentitytimelock',ID,json.dumps({"setunlockdelay":3}),'false','0',R2]); V('delay lock set (flags 2, timelock 3)',s and s['flags']==2 and s['timelock']==3,s and (s['flags'],s['timelock']) or o)
o=send('sendcurrency while delay-locked'); V('send refused while locked','locked' in o.lower(),o.replace('\n',' ')[:160])
h=height(); s,o=step(f'Unlock request: unlockatblock = current height ({h})',['setidentitytimelock',ID,json.dumps({"unlockatblock":h}),'false','0',R2])
V('unlock request: timelock is not the number passed; it is about height+1+20+3',s and s['timelock']!=h and h+20<=s['timelock']<=h+30,s and (h,s['flags'],s['timelock'],s['height']) or o)
T=s['timelock']; note(it,f'unlockatblock passed: {h}. timelock now: {T} (= {T-h} blocks after the height passed in).\n')
o=send('sendcurrency before the timelock height'); V('send refused before timelock height','locked' in o.lower(),o.replace('\n',' ')[:160])
print(f'waiting for height > {T} (now {height()})',flush=True)
import time
t=time.time()
while height()<=T:
    if time.time()-t>6*3600: print('FAIL gave up waiting for the timelock height',flush=True); raise SystemExit(1)
    time.sleep(20)
o=send('sendcurrency after the timelock height has passed'); V('send works after timelock height','success' in o,o.replace('\n',' ')[:160])
print('FLOW C DONE',flush=True)
