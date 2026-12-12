import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc import *
def R(item,argv,**k): return run(item,argv,show=False,**k)
def V(name,ok,detail=''): print(('PASS ' if ok else 'FAIL ')+name+'  '+str(detail)[:260],flush=True)
ID='wikiaudit3@'; WA='iFLRqx76KiQZvToRcneN36CmZkHHTGXJvJ'; WA2='i6dSwHKEaoQPo8oX2pmKKanetUu5hrR8bn'; ME='i89W2w2MPMKyiqHtPGDFSN7GKERxcHQkz9'
def step(it,label,argv):
    before=ident(ID)['txid']; note(it,f'\n## {label}\n'); rc_,out,ev=R(it,argv,maxlen=300)
    if rc_!=0: return None,out
    s=wait_ident(ID,before); note(it,f'Confirmed in block {s["height"]}. getidentity: status {s["status"]}, flags {s["flags"]}, timelock {s["timelock"]}, revocationauthority {s["rev"]}, recoveryauthority {s["rec"]}\n'); return s,out
def send(it,label):
    note(it,f'\n## {label}\n'); rc_,out,ev=R(it,['sendcurrency',ID,json.dumps([{"address":SB,"amount":0.02}])],maxlen=300)
    if rc_==0 and out.strip().startswith('opid'): return opstatus(it,out.strip().split('\n')[-1])[1]
    return out
it='4-revoked-identity'; note(it,'# 4. A revoked identity: send error and updates\n\nTest identity: wikiaudit3@ (VRSCTEST), holding about 0.15 VRSCTEST. Revocation authority wikiaudit@, recovery authority wikiaudit2@.\n')
s0=ident(ID); V('start state active with separate authorities',s0['status']=='active' and s0['rev']==WA and s0['rec']==WA2,s0)
s,_=step(it,'Revoke',['revokeidentity',ID,'false','false','0',SB]); V('revoked',s and s['status']=='revoked',s and (s['status'],s['flags']))
o=send(it,'sendcurrency from the revoked identity'); V('send from revoked fails with the UTXO message','failed' in o and 'Could not find enough UTXOs' in o.replace('\n',' '),o.replace('\n',' ')[:200])
b=R(it,['getcurrencybalance',ID]); note(it,'(the identity still holds its coins while revoked)\n')
s,o=step(it,'updateidentity on the revoked identity (no change)',['updateidentity',json.dumps({"name":"wikiaudit3"}),'false','false','0',SB]); V('update on revoked identity mined, still revoked',s and s['status']=='revoked',s and s['status'] or o)
it='2.7-recoveridentity-authorities'; note(it,'# 2.7 recoveridentity without the authority fields resets revocation and recovery to the identity itself\n\nTest identity: wikiaudit3@ (i-address '+ME+'). Before: revocation authority wikiaudit@ ('+WA+'), recovery authority wikiaudit2@ ('+WA2+'). It was revoked just before this (see 4-revoked-identity.txt).\n')
s,o=step(it,'Recover with the minimal JSON',['recoveridentity',json.dumps({"name":"wikiaudit3","primaryaddresses":[R3]}),'false','false','0',SB])
V('2.7 minimal recovery resets both authorities to the identity itself',s and s['status']=='active' and s['rev']==ME and s['rec']==ME,s and (s['rev'],s['rec']) or o)
note(it,'\n## A second revoke now fails\n'); a=R(it,['revokeidentity',ID,'false','false','0',SB]); V('second revoke refused',a[0]!=0 and 'recovery authority is itself' in a[1],a[1].replace('\n',' '))
s,o=step(it,'Put the authorities back with updateidentity',['updateidentity',json.dumps({"name":"wikiaudit3","revocationauthority":"wikiaudit@","recoveryauthority":"wikiaudit2@"}),'false','false','0',SB]); V('authorities restored',s and s['rev']==WA and s['rec']==WA2,s and (s['rev'],s['rec']) or o)
s,o=step(it,'Revoke again',['revokeidentity',ID,'false','false','0',SB]); V('revoked again',s and s['status']=='revoked',s and s['status'] or o)
s,o=step(it,'Recover with both authorities named',['recoveridentity',json.dumps({"name":"wikiaudit3","primaryaddresses":[R3],"minimumsignatures":1,"revocationauthority":"wikiaudit@","recoveryauthority":"wikiaudit2@"}),'false','false','0',SB])
V('recovery with authorities named keeps them',s and s['status']=='active' and s['rev']==WA and s['rec']==WA2,s and (s['rev'],s['rec']) or o)
o=send('4-revoked-identity','sendcurrency from the same identity after recovery'); V('send after recovery succeeds','success' in o,o.replace('\n',' ')[:160])
it='4-timelock-absolute'; note(it,'# 4. setidentitytimelock "unlockatblock" on an identity that is not delay-locked: an absolute lock\n')
h=height(); note(it,f'Chain height: {h}\n\n## A height inside the transaction expiry window is refused\n'); a=R(it,['setidentitytimelock',ID,json.dumps({"unlockatblock":h+5}),'false','0',SB]); V('absolute lock inside expiry window refused',a[0]!=0,a[1].replace('\n',' ')[:200])
h=height(); s,o=step(it,f'A height of tip + 25 ({h+25}) is accepted',['setidentitytimelock',ID,json.dumps({"unlockatblock":h+25}),'false','0',SB]); V('absolute lock tip+25 accepted',s and s['timelock']==h+25,s and (s['flags'],s['timelock']) or o)
o=send(it,'sendcurrency while locked'); V('send refused while locked','locked' in o.lower(),o.replace('\n',' ')[:200])
print('FLOW B DONE',flush=True)
