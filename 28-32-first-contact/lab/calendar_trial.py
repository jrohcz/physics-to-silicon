from inquire import *
CLOCKS=RESULTS/'seasons'
def observer():
    full=get(INQUIRY/'series.json')
    for item in full['records']:
        if item['complement'] and item['exact_reader']:
            return dict(index=item['index'],foundation=item['founder'],question=item['question'],reader=item['reader'],sign=item['sign'])
    raise RuntimeError('No complete policy in 28B. No combined claim possible.')
def heredity(agent):
    return agent['foundation']+(agent['question']<<8)+(agent['reader']<<16)
def store_year(n,p):
    cfg=get(p/'request.json')
    if not (p/'receipt.json').exists():n.collect(p)
    v=get(p/'receipt.json')['after']
    ensure(v['kind']==5 and v['job']==cfg['job'],'not a calendar')
    period=20 if cfg['b']>>24 else 240
    for part,size,item in [(0,624+32*period,'clocks'),(1,24+32*period,'visits')]:
        data=n.read(cfg['job'],part,size,136)
        ensure(data==n.read(cfg['job'],part,size,136),'time archive')
        write_new(p/(item+'.bin'),data)
    print(p.name,'candidate',struct.unpack_from('<4I',(p/'clocks.bin').read_bytes()),
          'outside',struct.unpack_from('<6I',(p/'visits.bin').read_bytes()),flush=True)
def take_year(n,p,pilot,index):
    sea=check_inheritance(n)
    selected=observer()
    cfg=dict(type='calendar-sanity' if pilot else 'calendar',shore='%016x'%sea,
             from_inquiry=selected,plan=digest(ROOT/'PLAN28C.md'))
    seed=0x65ece012 if pilot else (0x8ddf2601+index*0x9e3779b9)&0xffffffff
    n.run(p,135,seed,heredity(selected)+(int(pilot)<<24),b'',192 if pilot else 2304,cfg)
    store_year(n,p)
def measure(args):
    with Node() as n:
        if args==['pilot']:take_year(n,CLOCKS/'qualification',True,0)
        elif args[0]=='recover':store_year(n,CLOCKS/args[1])
        elif args[0]=='run':
            from judge28c import evaluate_c
            start=int(args[1]);end=int(args[2])
            ensure(0<=start<=end<8,'range')
            if start:ensure((CLOCKS/('%02d'%(start-1))/'assessment.json').is_file(),'prior trial')
            for index in range(start,end+1):
                p=CLOCKS/('%02d'%index)
                take_year(n,p,False,index)
                test=evaluate_c(p)
                save(p/'assessment.json',test)
                ensure(test['index']==index,'sequence')
                print('assessed',now(),test,flush=True)
        else: raise SystemExit('pilot | recover name | run start last')
if __name__=='__main__':measure(sys.argv[1:])
