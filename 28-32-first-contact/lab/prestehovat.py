"""The second part of PLAN-PRENOS.md. Endpoint preparing a new
rain world. No file from results/language is loaded by this program.
Only --collect uses hardware. Nothing is rebooted or written to disk there."""
from bench import *
import kapka
ECHO=RESULTS/'rain'/'echo'
FOLDER=ECHO/'transfer'
CODE='8d54'
WORDS=('BFBBF','FB')
PREP=('FFB','BBB','FBF','BBF')
def weather(bits):
    ensure(bits and not set(bits)-set('01'),'binary questions')
    return ''.join(WORDS[int(b)] for b in bits)
def packet(w):
    ensure(0<len(w)<=48 and not set(w)-set('BF'),'rain length')
    w+='B'*(-len(w)%8)
    return CODE+bytes(int(w[i:i+8].replace('B','0').replace('F','1'),2) for i in range(0,len(w),8)).hex()
def received():
    data=(ECHO/'future.bin').read_bytes()
    record=get(ECHO/'sealed.json')
    ensure(len(data)==25 and record['sha']==sha(data) and not data[-1]&63,'invalid handoff')
    return [(v>>s)&3 for v in data for s in (6,4,2,0)][:97]
def make_plan(suffix):
    ensure(len(suffix)==6 and set(suffix)<=set('01'),'six fresh coin flips')
    numbers=received()
    questions=['01111'+suffix,'11111'+suffix]
    packets=[packet(PREP[k]+weather(seq)) for k in numbers for seq in questions]
    return dict(plan=digest(ROOT/'PLAN-PRENOS.md'),seal=digest(ECHO/'sealed.json'),
            words=list(WORDS),code=CODE,prefix=list(PREP),suffix=suffix,questions=questions,
            packets=packets)
def record(folder,plan):
    folder.mkdir(exist_ok=True,parents=True)
    save(folder/'requests.json',plan)
    if (folder/'receipt.json').exists():return
    with Node() as n:
        before=kapka.awake(n)
        if not (folder/'start.json').exists():
            save(folder/'start.json',dict(before=before,utc=now(),requests=digest(folder/'requests.json')))
        for i,s in enumerate(plan['packets']):
            p=folder/('%03d.json'%i)
            if p.exists():continue
            rec=kapka.ask(n,bytes.fromhex(s))
            save(p,rec)
        save(folder/'receipt.json',dict(after=kapka.awake(n),utc=now(),retries=n.retries))
def check(folder,plan,when,native,san=False):
    first=get(folder/'start.json');receipt=get(folder/'receipt.json')
    ensure(get(folder/'requests.json')==plan and digest(folder/'requests.json')==first['requests'],'different prompts')
    ensure(first['before']['key']==receipt['after']['key']==kapka.identity(),'hardware identity')
    t=first['utc'];ensure(when<=t,'before planning')
    out=[]
    for i,key in enumerate(plan['packets']):
        b=get(folder/('%03d.json'%i))
        ensure(t<=b['sent']<=b['until'] and key==b['request'],'timeline')
        t=b['until'];out.append(bytes.fromhex(b['fields']))
    ensure(t<=receipt['utc'],'missing receipt')
    if native or san:kapka.arm(plan['packets'],b''.join(out),san)
    return out
def meta(plan,output):
    data=b''.join(output)
    return dict(queries=len(output),different=len(set(plan['packets'])),fields=len(data)//24,
                sent=sum(len(key)//2 for key in plan['packets']),returned=len(data),sha=sha(data))
def collect():
    FOLDER.mkdir(exist_ok=True,parents=True)
    p=FOLDER/'draw.json'
    if not p.exists():
        observed=get(ECHO/'sealed.json')
        ensure(len(received())==97 and observed['utc']<=now(),'cannot draw before sealing')
        save(p,dict(suffix=format(secrets.randbits(6),'06b'),utc=now(),seal=digest(ECHO/'sealed.json')))
    plan=make_plan(get(p)['suffix'])
    record(FOLDER,plan)
    print('Recorded',len(plan['packets']),'requests.',get(FOLDER/'receipt.json')['utc'])
if __name__=='__main__':
    if sys.argv[1:]==['--collect']:collect()
    else:print('The offline verification is in ozvena.py.')
