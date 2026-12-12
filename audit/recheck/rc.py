"""Re-check harness: runs a daemon command through the audit wrapper and appends a transcript."""
import subprocess, json, re, os, shlex, datetime, time
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# transcripts go to $RECHECK_OUT, or audit/recheck/out/<UTC date> (git-ignored) when it is not set
OUT=os.environ.get('RECHECK_OUT') or os.path.join(ROOT,'audit','recheck','out',datetime.datetime.utcnow().strftime('%Y-%m-%d'))
os.makedirs(OUT,exist_ok=True)
SB='RGpUcXT4cWi3uzajP3iUfkNqPyXwSi1Ncu'; R2='RY2rfsz8k2uBkcVGtESAH6Mwzgxb3Fp3yb'; R3='RTmL4eskC4oj4DTp5b7fE3XQdyHmTMURPy'
MASK=[]   # (text, replacement) pairs applied to transcripts
def now(): return datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')
def note(item, text):
    with open(f'{OUT}/{item}.txt','a') as f: f.write(text.rstrip('\n')+'\n')
def run(item, argv, net='testnet', maxlen=1800, show=True, timeout=200):
    p=subprocess.run(['python3','audit/vrsc.py','--net',net,'--page','recheck',*argv],cwd=ROOT,capture_output=True,text=True,timeout=timeout)
    ev=re.findall(r'\[evidence (E\d+)\]',p.stderr+p.stdout); ev=ev[0] if ev else '-'
    out=(p.stdout+('\n'+p.stderr if p.returncode else '')).strip()
    out='\n'.join(l for l in out.split('\n') if not l.startswith('[evidence'))
    shown=out if len(out)<=maxlen else out[:maxlen]+f'\n… ({len(out)-maxlen} more characters not shown)'
    flag='-testnet ' if net=='testnet' else ''
    text=f'$ verus {flag}'+' '.join(shlex.quote(a) for a in argv)+'\n'+shown+f'\n[{now()}, {"VRSCTEST" if net=="testnet" else "VRSC mainnet"}, exit {p.returncode}, audit call {ev}]\n'
    for a,b in MASK: text=text.replace(a,b)
    if item: note(item,text)
    if show: print(text[:900]); print()
    return p.returncode,out,ev
def j(out):
    i=min([x for x in (out.find('{'),out.find('[')) if x>=0],default=-1)
    return json.loads(out[i:]) if i>=0 else None
def height(): return int(run(None,['getblockcount'],show=False)[1])
def wait_block(n=1,maxmin=60):
    h0=height(); t=time.time()
    while height()<h0+n:
        if time.time()-t>maxmin*60: raise RuntimeError('no block in %d min'%maxmin)
        time.sleep(10)
    return height()
def ident(name):
    d=j(run(None,['getidentity',name],show=False)[1]); i=d['identity']
    return dict(status=d['status'],height=d['blockheight'],flags=i['flags'],timelock=i['timelock'],primary=i['primaryaddresses'],rev=i['revocationauthority'],rec=i['recoveryauthority'],cmm=i.get('contentmultimap',{}),txid=d['txid'])
def wait_ident(name,before_txid,maxmin=60):
    t=time.time()
    while True:
        s=ident(name)
        if s['txid']!=before_txid: return s
        if time.time()-t>maxmin*60: raise RuntimeError(f'{name} not updated in {maxmin} min')
        time.sleep(10)
def opstatus(item,opid,tries=30):
    for _ in range(tries):
        rc,out,ev=run(None,['z_getoperationstatus',json.dumps([opid])],show=False)
        if '"success"' in out or '"failed"' in out: break
        time.sleep(4)
    return run(item,['z_getoperationstatus',json.dumps([opid])],maxlen=700)
