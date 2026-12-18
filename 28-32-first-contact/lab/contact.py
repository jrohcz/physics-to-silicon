"""Finite run. A single block starts once and the host does not exchange
any further protocol messages until after the scheduled last day."""
from bench import *
from find32 import parse32
BANK=RESULTS/'contact'
def info(path,portion):
    data=(path/(portion+'.day')).read_bytes()
    n,first,second,tag=struct.unpack_from('<4I',data)
    ensure(len(data)==16+n*16,'account length')
    return (n,first,second,tag),list(struct.iter_unpack('<4Bi',data[16:]))
def check_inheritance(n):
    v=n.status(2)
    op,response,_=n.req(130)
    ensure(op==v['key'] and len(response)==8,'coast id')
    sea=struct.unpack('<Q',response)[0]
    ensure(sea!=0 and sea==parse32((RESULTS/'evolution'/'census.bin').read_bytes())[1],'not first full shore')
    return sea
def archive(n,p):
    cfg=get(p/'request.json')
    if not (p/'receipt.json').exists():n.collect(p)
    v=get(p/'receipt.json')['after']
    ensure(v['kind']==3 and v['job']==cfg['job'],'not this trial')
    size=16+16*(40 if cfg['b'] else 452)
    for k,item in enumerate(['inhabitants','visitor']):
        data=n.read(cfg['job'],k,size,129)
        ensure(data==n.read(cfg['job'],k,size,129),'account readback')
        write_new(p/(item+'.day'),data)
    print(p.name,'movements',info(p,'inhabitants')[0],'outside',info(p,'visitor')[0],flush=True)
def take(n,p,pilot,seed):
    sea=check_inheritance(n)
    cfg=dict(type='qualification' if pilot else 'contact',shore='%016x'%sea,
             plan=digest(ROOT/'PLAN28.md'))
    n.run(p,128,seed,int(pilot),b'',96 if pilot else 1084.8,cfg)
    archive(n,p)
def main(opt):
    with Node() as n:
        if opt==['pilot']:
            take(n,BANK/'qualification',True,0x76510712)
        elif opt[0]=='recover':
            archive(n,BANK/opt[1])
        elif opt[0]=='run':
            from judge28 import evaluate
            i=int(opt[1])
            end=int(opt[2])
            ensure(0<=i<=end<16,'series')
            seen=set()
            for index in range(end+1):
                p=BANK/('%02d'%index)
                if index>=i:
                    seed=(0x2800ea59+0x9e3779b9*index)&0xffffffff
                    take(n,p,False,seed)
                r=evaluate(p)
                ensure(r['index']==index and r['law'] not in seen,'unexpected deck')
                seen.add(r['law'])
                if index>=i:
                    save(p/'assessment.json',r)
                    print('assessed',now(),r,flush=True)
        else: raise SystemExit('pilot | recover name | run start last')
if __name__=='__main__':main(sys.argv[1:])
