"""Independent analysis of the real 32F/G records. Offline by default.
--live explicitly requests the two fixed acquisitions on our M92p."""
from bench import *
from register32 import compile_c,rnd,machine
from rain_graph import catalogue,N
from rain_twins import proof_f,proof_g,SPELL,pack,initial
from collections import Counter
import subprocess as sp,tempfile
OUT=RESULTS/'rain'
SIZES={'F':10042608,'G':3317776}
DAYS=1024
T=DAYS*16
SEA=0xefbbebfe37ef59ef
OP={'F':155,'G':157}

def folder(part):return OUT/part.lower()
def plans(part):
    names=['PLAN32F','DODATEK32F']+(['PLAN32G'] if part=='G' else [])
    return {f:digest(ROOT/(f+'.md')) for f in names}
def acquire(part):
    # A repeated command with the same id only retrieves the first result.
    # No operation accepts new data or a different graph from the client.
    p=folder(part);nbytes=SIZES[part];op=OP[part]
    p.mkdir(exist_ok=True,parents=True)
    if (p/'receipt.json').exists():return
    ensure((RESULTS/'old-water'/'finish.json').is_file(),'close RAM archive first')
    with Node() as n:
        before=machine(n)
        if not (p/'request.json').exists():
            save(p/'request.json',dict(utc=now(),before=before,job=1+secrets.randbelow(2**30),
                plans=plans(part),op=op,bytes=nbytes,image=label(before)))
        cfg=get(p/'request.json')
        ensure(cfg['plans']==plans(part) and cfg['before']['key']==before['key'] and
               cfg['bytes']==nbytes and cfg['op']==op,'bound trial')
        job=cfg['job']
        if not (p/'ready.json').exists():
            count,raw,meta=n.req(op,job,before['key'],timeout=60,attempts=2)
            ensure(count==nbytes and not raw,('32'+part,count))
            save(p/'ready.json',dict(utc=now(),job=job,cycles=meta[0],ns=meta[1],nj=meta[2]))
        data=n.read(job,0,nbytes,op+1)
        after=n.status(2)
        ensure(after['key']==before['key'] and after['sent']==after['returned'],'same machine')
        write_new(p/'m92p.z',zlib.compress(data,8))
        save(p/'receipt.json',dict(utc=now(),job=job,after=after,sha=sha(data),retries=n.retries))
        print('M92p 32'+part,len(data),sha(data),flush=True)

def recorded(part):
    p=folder(part)
    cfg=get(p/'request.json');mid=get(p/'ready.json');after=get(p/'receipt.json')
    data=zlib.decompress((p/'m92p.z').read_bytes())
    build=get(BUILD/'soutok'/'build.json')
    ensure(cfg['plans']==plans(part) and cfg['op']==OP[part],'plan 32'+part)
    ensure(cfg['image']=='soutok' and cfg['before']['key']==after['after']['key']==build['key'],'image')
    ensure(cfg['job']==mid['job']==after['job'] and cfg['utc']<=mid['utc']<=after['utc'],'order')
    ensure(sha(data)==after['sha'] and cfg['bytes']==len(data)==SIZES[part],'archive')
    return data

def native(part,seed,san=False):
    with tempfile.TemporaryDirectory() as td:
        binary=Path(td)/'rain'
        compile_c('rain_test.c',binary,san)
        arg=('G' if part=='G' else '')+str(seed)
        if san:
            for stop,code in [(1,1),(33,2)]:
                result=sp.run([str(binary),arg,str(stop)],capture_output=True)
                ensure(result.returncode==code and not result.stdout and
                       ('rc=%d '%code).encode() in result.stderr,'guard stops before export')
        return sp.check_output([str(binary),arg])

def initial_lines(weather):
    # Derive the waves from the generated weather independently.
    vals=[0,0]
    for i,c in enumerate(weather):vals[c=='F']|=1<<(16*i+12)
    out=bytearray()
    for v in vals:
        for i in range(DAYS//4):
            q=(v>>(64*i))&0xffffffffffffffff
            out.extend(struct.pack('<3Q',q,q*2,q*4))
    return out

def blocks(data,base,scenes,common):
    ensure(len(data)==base+(1 if common else scenes)*12288+scenes*T*33,'storage')
    orbit=base+(1 if common else scenes)*12288
    pond=orbit+scenes*T*8
    drops=pond+scenes*T*24
    for i in range(scenes):
        q=base+12288*(0 if common else i)
        yield (data[q:q+12288],data[orbit+i*T*8:orbit+(i+1)*T*8],
               data[pond+i*T*24:pond+(i+1)*T*24],data[drops+i*T:drops+(i+1)*T])

def timeline(parts,code,weather):
    lines,orbit,pond,actual=parts
    ensure(len(weather)==DAYS and lines==initial_lines(weather),'initial conditions')
    phases=[int(c,16) for c in code]
    loops=[sum(1<<(16*j+(t-c)%16) for j,c in enumerate(phases)) for t in range(16)]
    ensure(orbit==struct.pack('<16Q',*loops)*DAYS,'positions in every ring')
    pulses=[sum(1<<j for j,c in enumerate(phases) if t==c) for t in range(16)]
    spouts=[sum(1<<site for site,c in zip((40,23,45,18),phases) if t==c) for t in range(16)]
    front=old=drain=0
    packed=bytearray()
    inlet=bytearray()
    answers=[]
    for symbol in weather:
        port=1 if symbol=='B' else 5
        for t in range(16):
            p=pulses[t]
            rain=spouts[t]
            if t==0 or t==12:
                p|=(16 if t==0 else 64)<<(symbol=='F')
                rain|=1<<port
            inlet.append(p)
            near=(front<<8)|(front>>8)|((front&0x7f7f7f7f7f7f7f7f)<<1)|((front&0xfefefefefefefefe)>>1)
            front,old,drain=(rain|near)&SEA&~(front|old|drain),front,old
            packed.extend(struct.pack('<3Q',front,old,drain))
        answers.append((front>>59)&1)
    ensure(actual==inlet,'all eight output links, every step')
    ensure(pond==packed,'whole pond, every step')
    return answers

def check_f(data):
    ensure(len(data)==SIZES['F'],'size F')
    magic,seed,n,t,peak,valid,distinct,count=struct.unpack_from('<8I',data)
    ensure(magic==0x32304652 and seed and n==N and t==T and count==DAYS,'32F identifier')
    catalog=data[104:104+2*N]
    d=catalogue(catalog)
    ensure(d['peak']==peak and valid==d['valid'] and distinct==16,'32F catalogue')
    programs=['%04x'%j for j in struct.unpack_from('<18I',data,32)]
    ensure(programs==d['representatives']+['60bd','50bd'],'first representatives')
    rng=rnd(seed)
    weather=''.join('BF'[next(rng)&1] for _ in range(DAYS))
    cases=[int(c=='F')*2+int(e=='F') for c,e in zip(weather,weather[1:])]
    tape=[]
    for i,parts in enumerate(blocks(data,104+2*N+6,18,True)):
        ans=timeline(parts,programs[i],weather)
        f=i if i<16 else [1,7][i-16]
        correct=[(f>>(3-u))&1 for u in cases]
        ensure(ans[1:]==correct,('faulty D8',i))
        tape.append(dict(program=programs[i],rule=format(f,'04b'),answers=len(correct),
                         trace=sha(parts[2]),first=''.join(map(str,ans[1:33]))))
    ensure(set(cases)==set(range(4)),'missing weather transitions')
    return dict(**d,sha=sha(data),seed=seed,fields=18*T,checked=18*(DAYS-1),
                events=[cases.count(i) for i in range(4)],input=weather,streams=tape,proof=proof_f())

def weather_g(index,seed):
    if index<2:return 'BF'[index]+'B'+'FB'*511,[]
    stream=rnd(seed)
    if index<4:
        actions=[3,0,1,0,2,1,2,3]+[next(stream)%4 for _ in range(196)]
    else:
        actions=[(next(stream)>>8)%2 for _ in range(204)]
    intro=('FBFF','FFFF')[index%2]
    return intro+''.join(SPELL[n] for n in actions),actions

def check_g(data):
    ensure(len(data)==SIZES['G'],'size G')
    magic,seed,count,t=struct.unpack_from('<4I',data)
    ensure(magic==0x32304752 and seed and count==DAYS and t==T,'32G identifier')
    cert=proof_g()
    held=[bytes.fromhex(v) for v in cert['held']]
    states=[bytes.fromhex(v) for v in cert['states']]
    assert len(set(states))==2
    table=((0,1),(1,0),(1,1),(0,0))
    transitions=set()
    scenes=[]
    for i,parts in enumerate(blocks(data,16,6,False)):
        word='0039' if i<2 else '00b5'
        weather,commands=weather_g(i,seed)
        ans=timeline(parts,word,weather)
        def end(days):
            j=days*16*24
            return parts[2][j-24:j]
        if i<2:
            for day in range(2,DAYS+1,2):
                ensure(ans[day-1]==1-i and end(day)==held[i],'repeated memory')
            scenes.append(dict(word=word,start=weather[:2],repeats=511,observed=512,bit=1-i))
            continue
        x=i%2
        ensure(ans[3]==x and end(4)==states[x],'prepared memory')
        for k,cmd in enumerate(commands):
            if i<4:transitions.add((x,cmd))
            x=table[cmd][x]
            day=4+(k+1)*5
            ensure(ans[day-1]==x and end(day)==states[x],'rewriting complete water')
            if i>=4:ensure(x==(i+sum(commands[:k+1]))%2,'running parity')
        scenes.append(dict(word=word,start=weather[:4],steps=len(commands),
                           counts=[commands.count(j) for j in range(4)],last=x,parity=i>=4))
    ensure(len(transitions)==8,'coverage')
    return dict(sha=sha(data),seed=seed,fields=T*6,twin_readings=DAYS,actions=4*204,parity=2*204,
                transitions=len(transitions),scenes=scenes,proof=cert)

def verify(recompile=False,save_it=False,san=False,demo=False):
    output={}
    for part in ('F','G'):
        data=native(part,3228,san) if demo else recorded(part)
        if not demo and (recompile or san):
            seed=struct.unpack_from('<I',data,4)[0]
            ensure(data==native(part,seed,san),'independent native replay')
        d=check_f(data) if part=='F' else check_g(data)
        if not demo:
            p=folder(part)/'assessment.json'
            if save_it:save(p,d)
            ensure(get(p)==d,'summary 32'+part)
        output[part]=d
    return output
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--live',action='store_true')
    args.add_argument('--demo',action='store_true')
    args.add_argument('--san',action='store_true')
    a=args.parse_args()
    ensure(not(a.live and a.demo),'one mode only')
    if a.live:
        for part in ('F','G'):acquire(part)
    elif a.demo:print('Zkouška na hostiteli, bez Lenova.',flush=True)
    check=verify(True,a.live,a.san,a.demo)
    print({k:check['F'][k] for k in ('meanings','fields','checked','memory','witnesses','best')})
    print({k:check['G'][k] for k in ('fields','transitions','twin_readings','actions','parity')})
