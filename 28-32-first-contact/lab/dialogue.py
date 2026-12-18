"""Bounded two-core experiment 28F. The firmware already contains the
experimental apparatus. No training examples or rules leave this client."""
from judge28f import *
def store_f(n,p):
    cfg=get(p/'request.json')
    if not (p/'receipt.json').exists():n.collect(p)
    v=get(p/'receipt.json')['after']
    ensure(v['kind']==8 and v['job']==cfg['job'],'not 28F')
    for part,size,name in [(0,5224,'speaker'),(1,544,'elder')]:
        data=n.read(cfg['job'],part,size,154)
        ensure(data==n.read(cfg['job'],part,size,154),'readback')
        write_new(p/(name+'.bin'),data)
def take(n,p,test):
    v=machine(n)
    cfg=dict(type='dialogue',plan=digest(PACT),dictionary=sha(machine_data()))
    n.run(p,153,v['key'],int(test),b'',33.6 if test else 273.6,cfg)
    store_f(n,p)
def run(args):
    with Node() as n:
        if args==['pilot']:take(n,BOOK/'qualification',True)
        elif args[0]=='recover' and args[1] in ['qualification']+['%02d'%i for i in range(8)]:
            p=BOOK/args[1]
            store_f(n,p)
            save(p/'assessment.json',evaluate_f(p,True))
        elif args[0]=='run':
            first,last=map(int,args[1:])
            ensure(0<=first<=last<8 and (BOOK/'qualification'/'assessment.json').is_file(),'pilot')
            for index in range(first,last+1):
                if index:ensure((BOOK/('%02d'%(index-1))/'assessment.json').is_file(),'preceding')
                p=BOOK/('%02d'%index)
                take(n,p,False)
                report=evaluate_f(p,True)
                save(p/'assessment.json',report)
                print(now(),report,flush=True)
        else:raise SystemExit('dialogue.py pilot | run 0 7 | recover NN')
if __name__=='__main__':run(sys.argv[1:])
