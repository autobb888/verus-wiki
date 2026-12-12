"""Item 1.1. REFUSES to run on v1.3.0, where this call freezes the node until it is killed."""
import sys,os,subprocess,json,time,datetime,threading,re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rc import note,now,run,j
import vrsc
IT='1.1-getcurrencyconverters-freeze'; C='verusd-testnet'; LOG='/root/.komodo/vrsctest/debug.log'
flags,secrets=vrsc.credentials('testnet')
def P(s): print(s,flush=True); note(IT,s)
def cli(argv,timeout,clienttimeout):
    t=time.time()
    try:
        p=subprocess.run(['docker','exec',C,'verus','-testnet',*flags,f'-rpcclienttimeout={clienttimeout}',*argv],capture_output=True,text=True,timeout=timeout)
        out=vrsc.redact((p.stdout+p.stderr).strip(),secrets); return p.returncode,out,time.time()-t
    except subprocess.TimeoutExpired:
        return None,'(no answer; client given up)',time.time()-t
def tip():
    o=subprocess.run(['docker','exec',C,'sh','-c',f"tail -c 200000 {LOG} | grep UpdateTip | tail -1 | cut -c1-120"],capture_output=True,text=True).stdout.strip()
    return re.sub(r'new best=([0-9a-f]{8})[0-9a-f]+',r'new best=\1…',o)
def cpu():
    pid=subprocess.run(['docker','inspect','-f','{{.State.Pid}}',C],capture_output=True,text=True).stdout.strip()
    o=subprocess.run(['top','-H','-b','-n','2','-d','2','-w','160','-p',pid,'-o','%CPU'],capture_output=True,text=True).stdout
    blk=o.split('\n\n')[-1].strip().split('\n') if '\n\n' in o else o.split('\n')
    rows=[l.split() for l in o.split('\ntop - ')[-1].split('\n') if re.match(r'\s*\d+\s',l)][:3]
    return '; '.join(f'{r[-1]} {r[8]}% CPU (cpu time {r[10]})' for r in rows)
def probe(label):
    rc_,out,dt=cli(['getblockcount'],40,20)
    ans=out.replace('\n',' ')[:120] if rc_ is not None else out
    P(f'[{now()}] {label}\n    getblockcount (20 s client timeout): {ans}   [{dt:.0f} s]\n    last UpdateTip in debug.log: {tip()}\n    busiest threads of verusd: {cpu()}')
    return rc_==0

note(IT,'# 1.1 getcurrencyconverters with "amount" and no "slippage"\n\nRun on the VRSCTEST node as the last step of the check. Commands were sent with the node\'s own CLI inside its container (RPC user and password left out below). On v1.3.0 this call froze the node twice; v1.3.0-1 fixed it.\n')
_v=json.loads(cli(['getinfo'],60,30)[1]).get('VRSCversion')
if _v=='1.3.0': print('refusing: this node runs v1.3.0, where the call freezes the daemon'); raise SystemExit(3)
P('## Before')
rc_,out,dt=cli(['getinfo'],60,30); d=json.loads(out)
P(f'getinfo: VRSCversion {d.get("VRSCversion")}, version {d.get("version")}, blocks {d.get("blocks")}, longestchain {d.get("longestchain")}, connections {d.get("connections")}')
probe('baseline')
def summ(out):
    try:
        dd=json.loads(out)
        if isinstance(dd,list):
            names=[x.get('fullyqualifiedname','?') for x in dd if isinstance(x,dict)]
            extra=[]
            for x in dd:
                if isinstance(x,dict):
                    for k in ('targetamount','sourceamounts'):
                        if k in x: extra.append(f'{x.get("fullyqualifiedname","?")}: {k} = {json.dumps(x[k])}')
            return f'a list of {len(dd)} entr{"y" if len(dd)==1 else "ies"}: {names}'+(('\n   '+'\n   '.join(extra)) if extra else '')
        return 'JSON: '+json.dumps(dd)[:300]
    except Exception: return 'output: '+out[:400].replace('\n',' ')
def call(label,q,timeout,ct):
    P(f'\n## {label}')
    res={}
    def go(): res['r']=cli(['getcurrencyconverters',json.dumps(q)],timeout,ct)
    t0=time.time(); P(f"[{now()}] $ verus -testnet -rpcclienttimeout={ct} getcurrencyconverters '{json.dumps(q)}'")
    th=threading.Thread(target=go); th.start(); alive=[]
    for at,lab in ((15,'15 s after the call'),(60,'1 minute after'),(300,'5 minutes after'),(600,'10 minutes after'),(ct-10,'just before the client timeout')):
        if at>=ct: continue
        while time.time()-t0<at and th.is_alive(): time.sleep(0.5)
        if not th.is_alive(): break
        alive.append(probe(lab))
    th.join(); rc_,out,dt=res['r']
    P(f'[{now()}] -> exit {rc_} after {dt:.1f} s; {summ(out)}')
    ok=probe('after the call ended')
    return rc_,out,dt,alive,ok
CTL={"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":10,"slippage":0.01}
call('Control: the call with "slippage"',CTL,200,180)
TST={"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":10}
rc_,out,dt,alive,ok=call('The call that froze v1.3.0: no "slippage"',TST,960,900)
if rc_ is None or not ok:
    P('\nRESULT: the call did NOT return within the 900 s client timeout'+('' if ok else ', and the node does not answer getblockcount')+'. No further calls were made.')
    print('VERDICT: NOT FIXED',flush=True); raise SystemExit(2)
P(f'\nRESULT: the call returned after {dt:.1f} s (exit {rc_}) and the node kept answering.')
more=[('Variation: a small amount, no "slippage"',{"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":0.00000001}),
      ('Variation: 50000 USD, no "slippage"',{"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":50000}),
      ('Variation: 1000000000 USD (more than any reserve holds), no "slippage"',{"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":1000000000}),
      ('Variation: two source currencies, no "slippage"',{"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"},{"currency":"VRSC-USD"}],"amount":10}),
      ('Variation: the other direction, no "slippage"',{"convertto":"VRSCTEST","fromcurrency":[{"currency":"USD"}],"amount":10}),
      ('Variation: 1000000000 VRSCTEST from USD, no "slippage"',{"convertto":"VRSCTEST","fromcurrency":[{"currency":"USD"}],"amount":1000000000}),
      ('Variation: converting to a basket currency itself, no "slippage"',{"convertto":"VRSC-USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":10})]
allok=True
for lab,q in more:
    r=call(lab,q,660,600)
    if r[0] is None or not r[4]:
        P('\nRESULT: this variation did NOT return within the 600 s client timeout'+('' if r[4] else ', and the node does not answer getblockcount')+'. No further calls were made.'); allok=False; break
rc2,out2,dt2=cli(['getinfo'],60,30)
try: d=json.loads(out2); P(f'\n## After\ngetinfo: VRSCversion {d.get("VRSCversion")}, blocks {d.get("blocks")}, longestchain {d.get("longestchain")}, connections {d.get("connections")}, errors {d.get("errors")!r}')
except Exception: P('\n## After\ngetinfo: '+out2[:200])
print('VERDICT: '+('RETURNED, all variations too' if allok else 'main call returned; a variation did not'),flush=True)
