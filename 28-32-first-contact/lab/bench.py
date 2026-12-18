#!/usr/bin/env python3
"""Read or start bounded experiments on the dedicated M92p only."""
import argparse,datetime,hashlib,json,secrets,socket,struct,time,sys,zlib
from pathlib import Path
from build import ROOT, BUILD, sha, digest
RESULTS=ROOT/'results'
NAMES='magic key cpuid leaf6 bsp smt_shift smt package_threads apic tsc_mhz esu local_dts package_dts launch online remote_id topology boot_dts remote6 skew_lo skew_hi roundtrip_cycles job kind flags dual n n2 cut cut2 late late2 elapsed_lo elapsed_hi sent returned min_margin'.split()
MAGIC=0x28320001
def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='milliseconds')
def ensure(what,why):
    if not what:raise ValueError(why)
def write_new(path,b):
    if path.exists():
        ensure(path.read_bytes()==b,'different existing file '+str(path))
    else:
        with path.open('xb') as f:f.write(b)
def save(p,doc):
    write_new(p,(json.dumps(doc,ensure_ascii=False,indent=2)+'\n').encode())
def get(p):
    return json.loads(p.read_bytes())
def decode(raw):
    keys=NAMES+(['nap','nap2'] if len(raw)==4*(len(NAMES)+2) else [])
    v=dict(zip(keys,struct.unpack('<%dI'%len(keys),raw)))
    ensure(v['magic']==MAGIC,'other image')
    v['skew']=struct.unpack('<q',struct.pack('<2I',v['skew_lo'],v['skew_hi']))[0]
    v['elapsed']=round((v['elapsed_lo']+(v['elapsed_hi']<<32))/(v['tsc_mhz']*1e6),6)
    return v
def dts(v):
    return (v>>16)&127
def brief(v):
    return dict(key=hex(v['key']),cpu=hex(v['cpuid']),leaf6=hex(v['leaf6']),
                cores=(v['bsp'],v['remote_id']),wake=v['launch'],nap=[v.get('nap'),v.get('nap2')],clock=[v['skew'],v['roundtrip_cycles']],
                margins=[dts(v['local_dts']),dts(v['package_dts'])],
                job=v['job'],elapsed=v['elapsed'],records=[v['n'],v['n2']],late=[v['late'],v['late2']],
                guards=[v['flags'],v['cut'],v['cut2']])
def label(v):
    for path in BUILD.glob('*/build.json'):
        doc=get(path)
        if doc['key']==v['key']:
            ensure(digest(path.with_name('tide.pxe'))==doc['sha256'],'image changed')
            return doc['label']
    raise ValueError('unknown build '+str(brief(v)))
class Node:
    dest=('10.92.0.10',9292)
    def __init__(self):
        self.socket=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.socket.bind(('10.92.0.1',0))
        self.seq=secrets.randbelow(2**30)
        self.retries=0
    def __enter__(self):return self
    def __exit__(self,*_):self.socket.close()
    def req(self,op,k=0,a=0,b=0,body=b'',attempts=2,timeout=.45):
        self.seq+=1
        data=struct.pack('<6I',0x32424149,self.seq,op,k,a,b)+body
        for t in range(attempts):
            if t:self.retries+=1
            self.socket.sendto(data,self.dest)
            end=time.monotonic()+timeout
            while time.monotonic()<end:
                self.socket.settimeout(max(.001,end-time.monotonic()))
                try:raw,addr=self.socket.recvfrom(2048)
                except socket.timeout:break
                if addr!=self.dest or len(raw)<48:continue
                head=struct.unpack_from('<4I4Q',raw)
                if head[:3]!=(0x32424f4b,self.seq,op):continue
                return head[3],raw[48:],head[4:]
        raise socket.timeout('no response op %d'%op)
    def status(self,wait=0):
        until=time.monotonic()+wait
        while True:
            try:
                code,b,_=self.req(120,attempts=1)
                ensure(code==MAGIC,'not a TIDE image')
                return decode(b)
            except OSError:
                if time.monotonic()>=until:raise
                time.sleep(.25)
    def read(self,job,which,length,op=121):
        result=bytearray()
        while len(result)<length:
            n,data,_=self.req(op,job,which,len(result),attempts=5,timeout=.25)
            ensure(n==len(data) and n==min(1280,length-len(result)),('data',op,n,length,len(result),len(data)))
            result.extend(data)
        return bytes(result)
    def run(self,path,op,a,b,payload,secs,notes,job=None):
        path=Path(path)
        path.mkdir(exist_ok=False,parents=True)
        pre=self.status(2)
        print('before',brief(pre),flush=True)
        ensure(pre['sent']==pre['returned'],'unclosed external job')
        build=label(pre)
        img=get(BUILD/build/'build.json')
        job=job or secrets.randbelow(2**30)+1
        ensure(job!=pre['job'],'duplicate id')
        conf=dict(utc=now(),before=pre,image=build,image_sha=img['sha256'],job=job,op=op,a=a,b=b,payload=payload.hex(),seconds=secs,notes=notes)
        save(path/'request.json',conf)
        t=time.monotonic()
        try:
            code,_,_=self.req(op,job,a,b,payload,attempts=1,timeout=1)
            ensure(code==job,('rejected',hex(code)))
            ack=True
        except socket.timeout:
            ack=False
        print('scheduled',path.name,'id',job,'ack',ack,'seconds',secs,flush=True)
        time.sleep(max(0,t+secs+.17-time.monotonic()))
        self.collect(path,ack,t)
    def collect(self,path,ack=None,start=None):
        p=Path(path)
        req=get(p/'request.json')
        post=self.status(45)
        print('after',brief(post),flush=True)
        ensure(post['key']==req['before']['key'] and post['job']==req['job'],'different run')
        doc=dict(utc=now(),after=post,ack=ack,sha={},response_time=None if not start else round(time.monotonic()-start,6))
        for index,n in enumerate([post['n'],post['n2']]):
            if not n:continue
            raw=self.read(post['job'],index,32*n)
            filename=('shore' if index==0 else 'sky')+'.bin.z'
            write_new(p/filename,zlib.compress(raw,8))
            doc['sha'][filename]=sha(raw)
        doc['readback']=self.status(3)
        doc['retries']=self.retries
        ensure(doc['readback']['job']==post['job'],'changed while reading')
        if not (p/'receipt.json').exists():save(p/'receipt.json',doc)
        ensure(not any(post[q] for q in ['flags','cut','cut2']),'thermal or clock guard, see receipt')
def samples(path,ap=0):
    p=Path(path)
    name=['shore.bin.z','sky.bin.z'][ap]
    data=zlib.decompress((p/name).read_bytes())
    ensure(sha(data)==get(p/'receipt.json')['sha'][name],'hash')
    return list(struct.iter_unpack('<5I2H2I',data))
def pilot(p,name,ms,slots,dual=True):
    ensure(ms%25==0 and 25<=ms<=10000 and 0<len(slots)<=1024 and len(slots)*ms<=1500000,'pilot time')
    p.run(RESULTS/name,122,ms//25,int(dual),bytes(map(int,slots)),ms*len(slots)/1000,dict(type='pilot',ms=ms,slots=slots))
if __name__=='__main__':
    with Node() as n:
        opt=sys.argv[1:]
        if not opt or opt[0]=='status':
            v=n.status(2)
            print(label(v),brief(v),v)
        elif opt[0]=='pilot':
            pilot(n,opt[1],int(opt[2]),opt[3],len(opt)<5)
        elif opt[0]=='collect':
            n.collect(RESULTS/opt[1])
        else: raise SystemExit('status, pilot <name> <ms> <slots> [solo], collect <name>')
