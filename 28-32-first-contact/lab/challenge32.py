from wakes import *
import subprocess as sp,tempfile
ZSIZE=153504

def point_after(field,n):
    start,loop=orbit(field,0)
    if n>=start:return loop[(n-start)%len(loop)]
    for _ in range(n):field=tick(field)
    return field
def scalar_evidence(sea):
    data=bytearray()
    last=[]
    for plan in (TIMER,SPLIT,REL):
        paths=[stop_field(sea,j,plan,96) for j in range(4)]
        for path in paths:
            for field in path:data.extend(encode(field))
            last.append(point_after(path[-1],1000003))
    for w in last:data.extend(encode(w))
    phases=[path[t] for path in paths for t in range(54,58)]
    for e in moves(sea):
        for v in phases:
            w=lift(v,e)
            for _ in range(12):
                data.extend(encode(w)[:8])
                w=tick(w)
    for v in phases:
        for i in BOARD:
            if v[i]<0:continue
            for value in (0,1,2,3):
                if v[i]==value:continue
                q=list(v);q[i]=value
                data.extend(encode(point_after(tuple(q),256)))
    ensure(len(data)==ZSIZE,'trace size')
    return bytes(data)
def independent(p=WAVES):
    sea,_=scenery()
    result=summary(sea)
    ensure(result==get(p/'dynamics.json'),'pre-device recurrence claim changed')
    return scalar_evidence(sea)
def check(p=WAVES,native=False,host_only=False):
    data=independent(p)
    print('scalar',sha(data),len(data),flush=True)
    if native:
        with tempfile.TemporaryDirectory() as d:
            exe=Path(d)/'proof'
            sp.run(['clang','-O3','-Wall','-Wextra','-Wno-unused-function','-Werror',str(ROOT/'proof.c'),'-o',str(exe)],check=True)
            blob=sp.check_output([exe])
            ensure(data==blob,'native recurrence replay')
            print('native',sha(blob),len(blob),flush=True)
    if not host_only:
        rec=get(p/'hardware.json')
        dev=zlib.decompress((p/'m92p.z').read_bytes())
        ensure(data==dev and sha(dev)==rec['sha'],'device recurrence')
        ensure(rec['before']['key']==rec['after']['key']==get(BUILD/rec['label']/'build.json')['key'],'firmware')
        print('M92p',sha(dev),len(dev))
def live(p=WAVES):
    from contact import check_inheritance
    with Node() as n:
        sea=check_inheritance(n)
        pre=n.status(2)
        start=now()
        job=secrets.randbelow(2**30)+1
        code,raw,meta=n.req(131,job,pre['key'],attempts=1,timeout=10)
        ensure(code==ZSIZE and not raw,('on-chip trace',code))
        a=n.read(job,0,ZSIZE,132)
        ensure(a==n.read(job,0,ZSIZE,132),'trace read twice')
        post=n.status(2)
        result=dict(utc=start,completed=now(),before=pre,after=post,job=job,terrain='%016x'%sea,
                    cycles=meta[0],nanoseconds=meta[1],nj=meta[2],sha=sha(a),label=label(pre),retries=n.retries)
        write_new(p/'m92p.z',zlib.compress(a,8))
        save(p/'hardware.json',result)
if __name__=='__main__':
    if '--live' in sys.argv:live()
    check(native='--native' in sys.argv,host_only='--offline' in sys.argv)
