from contact import *
from water import outputs
INQUIRY=RESULTS/'inquiry'
def founders(sea):
    prof=outputs(sea)
    return [next(e for e,v in prof.items() if v==mask) for mask in range(16)]
def archive_b(n,p):
    cfg=get(p/'request.json')
    if not (p/'receipt.json').exists():n.collect(p)
    v=get(p/'receipt.json')['after']
    ensure(v['kind']==4 and v['job']==cfg['job'],'not an inquiry')
    count=32 if cfg['b']>>7 else 632
    for part,size,item in [(0,24*(1+count),'questions'),(1,16+8*count,'weather')]:
        data=n.read(cfg['job'],part,size,134)
        ensure(data==n.read(cfg['job'],part,size,134),'inquiry readback')
        write_new(p/(item+'.bin'),data)
    print(p.name,'movement codes',struct.unpack_from('<6I',(p/'questions.bin').read_bytes()),
          'sky',struct.unpack_from('<4I',(p/'weather.bin').read_bytes()),flush=True)
def take_b(n,p,pilot,index):
    sea=check_inheritance(n)
    e=founders(sea)[index]
    cfg=dict(type='probe-sanity' if pilot else 'probe',shore='%016x'%sea,
             plan=digest(ROOT/'PLAN28B.md'))
    seed=0x66551ec0 if pilot else (0x1237c5e1+index*0x9e3779b9)&0xffffffff
    n.run(p,133,seed,e+128*int(pilot),b'',115.2 if pilot else 2275.2,cfg)
    archive_b(n,p)
def inquiry(args):
    with Node() as n:
        if args==['pilot']:take_b(n,INQUIRY/'qualification',True,6)
        elif args[0]=='recover':archive_b(n,INQUIRY/args[1])
        elif args[0]=='run':
            from judge28b import evaluate_b
            start=int(args[1]);end=int(args[2])
            ensure(0<=start<=end<16,'series')
            if start:ensure((INQUIRY/('%02d'%(start-1))/'assessment.json').is_file(),'prior trial')
            for index in range(start,end+1):
                p=INQUIRY/('%02d'%index)
                take_b(n,p,False,index)
                test=evaluate_b(p)
                save(p/'assessment.json',test)
                ensure(test['index']==index,'sequence')
                print('assessed',now(),test,flush=True)
        else: raise SystemExit('pilot | recover name | run start last')
if __name__=='__main__':inquiry(sys.argv[1:])
