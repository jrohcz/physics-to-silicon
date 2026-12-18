"""E32E. No network effect unless --live is supplied."""
from bench import *
from register_space import *
from contact import check_inheritance
import subprocess as sp,tempfile
OUT=RESULTS/'register'
TOTAL=5145160
PLAN=ROOT/'PLAN32E.md'
def compile_c(source,binpath,san=False):
    args=['clang','-std=c11','-Wall','-Wextra','-Wno-unused-function','-Werror','-O3']
    if san:args+=['-fsanitize=address,undefined','-fno-sanitize-recover=all','-g','-fno-omit-frame-pointer']
    sp.run(args+[str(ROOT/source),'-o',str(binpath)],cwd=ROOT,check=True)
def native(seed,san=False):
    with tempfile.TemporaryDirectory() as td:
        binary=Path(td)/'reg'
        compile_c('register_test.c',binary,san)
        return sp.check_output([str(binary),str(seed)])
def head(data):
    ensure(len(data)==TOTAL,'register trace length')
    magic,n,admitted,functions,meanings,readings,span,seed,ticks=struct.unpack_from('<8IQ',data)
    ensure(magic==0x32304552 and seed and n==400400,'incomplete E32E')
    return dict(words=n,valid=admitted,single=functions,distinct=meanings,readings=readings,
                closure=span,seed=seed,ticks=ticks)
def machine(n):
    v=n.status(2)
    ensure(label(v)=='soutok' and v['sent']==v['returned'],'soutok idle required')
    ensure(check_inheritance(n)==0xefbbebfe37ef59ef,'terrain')
    return v
def acquire():
    ensure((RESULTS/'old-water'/'finish.json').is_file(),'close the preserved experiment first')
    OUT.mkdir(exist_ok=True)
    with Node() as n:
        v=machine(n)
        if not (OUT/'request.json').exists():
            save(OUT/'request.json',dict(utc=now(),before=v,job=1+secrets.randbelow(2**30),plan=digest(PLAN)))
        cfg=get(OUT/'request.json')
        ensure(cfg['plan']==digest(PLAN) and cfg['before']['key']==v['key'],'bound plan')
        code,raw,meta=n.req(151,cfg['job'],v['key'],timeout=60,attempts=2)
        ensure(code==TOTAL and not raw,('E32E',code))
        t=now()
        data=n.read(cfg['job'],0,TOTAL,152)
        ensure(n.status(2)['key']==v['key'],'resident soutok')
        write_new(OUT/'m92p.z',zlib.compress(data,8))
        if not (OUT/'receipt.json').is_file():
            save(OUT/'receipt.json',dict(job=cfg['job'],utc=t,complete=now(),sha=sha(data),
                 cycles=meta[0],ns=meta[1],nj=meta[2],retries=n.retries))
        print('M92p',head(data),sha(data),flush=True)
def machine_data():
    data=zlib.decompress((OUT/'m92p.z').read_bytes())
    cfg=get(OUT/'request.json');rec=get(OUT/'receipt.json')
    ensure(rec['sha']==sha(data) and cfg['job']==rec['job'] and cfg['plan']==digest(PLAN),'32E recording')
    ensure(cfg['before']['key']==get(BUILD/'soutok'/'build.json')['key'],'32E firmware')
    ensure(cfg['utc']<=rec['utc']<=rec['complete'],'32E timing')
    return data
def rnd(seed):
    while True:
        seed^=(seed<<13)&0xffffffff
        seed^=seed>>17
        seed^=(seed<<5)&0xffffffff
        yield seed
def codebook(data):
    raw=struct.unpack_from('<4096I',data,232+4*(256+16))
    return {i:v for i,v in enumerate(raw) if v}
def check(data):
    stats=head(data)
    tide=field_space()
    ensure(data[40:232]==b''.join(tide.image(i) for i in tide.prepared+tide.lock),'entrance and alignment')
    accepted,items,short,asks,tab,cycles=tide.catalogue()
    pos=232
    for d,size in ((short,256),(asks,16),(items,4096)):
        raw=struct.unpack_from('<%dI'%size,data,pos)
        ensure(dict((i,v) for i,v in enumerate(raw) if v)==d,'dictionary')
        pos+=4*size
    ensure(accepted==stats['valid'] and len(asks)==stats['readings']==16 and
           len(short)==stats['single'] and len(items)==stats['distinct'],'reported counts')
    words=sorted(short)
    routes=reach(words)
    ensure(len(routes)==256==stats['closure'],'incomplete transition family')
    for f in range(256):
        length=data[pos+f]
        path=data[pos+256+4*f:pos+256+4*f+4]
        ensure(length==len(routes[f]) and tuple(path)==routes[f]+(27,)*(4-length),'length or route')
    pos+=1280
    ensure(data[pos:pos+len(tab)]==tab,'one or more of 400400 rhythms disagree')
    pos+=len(tab)
    draw=rnd(stats['seed'])
    ticks=0
    touched=set()
    used=set()
    for i in range(16384):
        q,action=(i//4)%16,i//64
        m=i%4
        field=tide.prepared[m]
        seq=routes[action]+(27,)*(4-len(routes[action]))
        for j,word in enumerate([asks[q]]+[short[x] for x in seq]):
            gap=next(draw)%256
            ticks+=gap+100
            field,bit=tide.process(tide.idle(field,gap),word)
            touched.add(field)
            used.add(gap)
            ensure(data[pos+120+j]==gap and data[pos+125+j]==bit and
                   tide.image(field)==data[pos+j*24:pos+j*24+24],('program trace',i,j))
            if not j:ensure(bit==(q>>(3-m))&1,'answer to chosen question')
            else:m=mapping(seq[j-1])[m]
            ensure(tide.cls[field]==m,'meaning during execution')
        ensure(m==mapping(action)[i%4] and data[pos+130:pos+136]==bytes(6),'composed change')
        pos+=136
    field=tide.prepared[0];m=0
    for i in range(65536):
        if next(draw)&1:
            f=words[next(draw)%len(words)]
            word=short[f];m=mapping(f)[m]
            reply=None
        else:
            q=next(draw)%16
            word=asks[q];reply=(q>>(3-m))&1
        gap=next(draw)%256
        field,bit=tide.process(tide.idle(field,gap),word)
        touched.add(field)
        used.add(gap)
        ensure(tide.cls[field]==m and (reply is None or bit==reply),'continuous operation')
        ensure(data[pos:pos+32]==tide.image(field)+struct.pack('<IBB2x',word,gap,bit),('stream',i))
        ticks+=gap+100;pos+=32
    ensure(pos==len(data) and ticks==stats['ticks'],'duration or trace')
    triple=find_three(words)
    def pretty(action):
        return ''.join(map(str,mapping(action)))
    return dict(**stats,sha=sha(data),space=len(tide.fields),cycles=len(tide.loops),
        old=44,used_cycles=len(cycles),phases=sum(len(tide.loops[k]) for k in cycles),
        all_aligned=len(tide.cls),endpoints=len(touched),gaps=len(used),
        generators={pretty(f):unpack_rhythm(short[f]) for f in triple},
        histogram=[sum(len(x)==k for x in routes.values()) for k in range(5)],
        ask={format(q,'04b'):unpack_rhythm(asks[q]) for q in range(16)},
        pairs=4096,programs=16384,streak=65536,operations=5*16384+65536,errors=0)
def verify(recompile=False,save_it=False,san=False):
    data=machine_data()
    if recompile or san:ensure(native(head(data)['seed'],san)==data,'local build differs from M92p')
    evidence=check(data)
    if save_it:save(OUT/'assessment.json',evidence)
    ensure(get(OUT/'assessment.json')==evidence,'E32E summary')
    return evidence
if __name__=='__main__':
    args=sys.argv[1:]
    if '--live' in args:acquire()
    if '--demo' in args:
        print('Pouze místní zkouška.',flush=True)
        a=check(native(91273,'--san' in args))
    else:a=verify('--native' in args,'--live' in args or '--save' in args,'--san' in args)
    print({k:v for k,v in a.items() if k!='ask'})
