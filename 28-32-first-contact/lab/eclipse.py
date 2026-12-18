"""Only 'seal', 'pilot', 'run', 'recover' and 'finish' talk to the M92p.
Nothing here boots the machine or receives a command during a trial."""
from marbles import *
ARCHIVE=RESULTS/'old-water'
def words_on_device(raw):
    lo,hi,width,delay,*words=struct.unpack('<4I16H',raw)
    return dict(edges=[lo,hi],length=width,delay=delay,words=words)
def identify(water,sea):
    signature=[encode(field) for field in memory_phases(sea)]
    ensure(len(water)==13056 and len(set(signature))==16,'archive size')
    nums=[signature.index(water[i:i+24]) for i in range(0,len(water),24)]
    groups=[nums[i:i+16] for i in range(0,len(nums),16)]
    ensure(len(groups)==34 and all(sorted(p)==list(range(16)) for p in groups),'phase coverage')
    return groups
def match_alphabet(data,book):
    actual=words_on_device(data)
    expected=dict(edges=book['edges'],length=book['length'],delay=book['delay'],words=sorted(book['words']))
    ensure(actual==expected and len(set(actual['words']))==16,'no meaning labels')
    return actual
def inspect_raw(n,p,write=False):
    key=get(p/'seal-request.json')['job']
    wet=n.read(key,0,13056,146)
    alphabet=n.read(key,1,48,146)
    if write:
        ensure(n.read(key,0,len(wet),146)==wet and n.read(key,1,len(alphabet),146)==alphabet,'archive readback')
        write_new(p/'prior.bin',wet)
        write_new(p/'alphabet.bin',alphabet)
    ensure((p/'prior.bin').read_bytes()==wet and (p/'alphabet.bin').read_bytes()==alphabet,'preserved water')
    return wet,alphabet
def seal(n,p=ARCHIVE):
    sea=check_inheritance(n)
    v,(volume,card,stage)=board(n)
    book=get(FOREVER/'hardware.json')
    ensure(label(v)=='river' and volume==book['job'] and stage!=1,'unconfirmed 32C')
    ensure(get(FOREVER/'trials.json')['correct']==256,'32C did not pass')
    p.mkdir(exist_ok=True,parents=True)
    req=p/'seal-request.json'
    if not req.exists():
        save(req,dict(utc=now(),before=v,job=ticket([volume,card,v['job']]),label=label(v),
                      terrain='%016x'%sea,plan=digest(ROOT/'PLAN28E.md'),from32=volume))
    cfg=get(req)
    ensure(cfg['plan']==digest(ROOT/'PLAN28E.md') and cfg['before']['key']==v['key'],'staged image')
    if not (p/'seal.json').exists():
        code,raw,meta=n.req(145,cfg['job'],v['key'],attempts=1,timeout=60)
        ensure(code==13056 and not raw,('past failed',code))
        wet,alphabet=inspect_raw(n,p,True)
        groups=identify(wet,sea)
        match_alphabet(alphabet,book['summary'])
        save(p/'seal.json',dict(utc=now(),after=n.status(),job=cfg['job'],groups=len(groups),
                                sha=sha(wet),alphabet_sha=sha(alphabet),cycles=meta[0],ns=meta[1],nj=meta[2]))
    else:inspect_raw(n,p)
    print('archived before choosing the laws',get(p/'seal.json')['utc'],digest(p/'prior.bin'),flush=True)
def store_lessons(n,p):
    cfg=get(p/'request.json')
    if not (p/'receipt.json').exists():n.collect(p)
    v=get(p/'receipt.json')['after']
    ensure(v['kind']==7 and v['job']==cfg['job'],'not an archive experiment')
    for part,size,item in [(0,3904,'lessons'),(1,2072,'judge')]:
        data=n.read(cfg['job'],part,size,148)
        ensure(data==n.read(cfg['job'],part,size,148),'repeat answer')
        write_new(p/(item+'.bin'),data)
    print(p.name,'program',struct.unpack_from('<8I',(p/'lessons.bin').read_bytes()),
          'outside',struct.unpack_from('<6I',(p/'judge.bin').read_bytes()),flush=True)
def lessons(n,p,pilot,index):
    sea=check_inheritance(n)
    wet,alphabet=inspect_raw(n,ARCHIVE)
    notes=dict(type='old-water-pilot' if pilot else 'old-water',shore='%016x'%sea,
               plan=digest(ROOT/'PLAN28E.md'),prior=sha(wet),alphabet=sha(alphabet))
    seed=0x9d8d7213 if pilot else (0x903083eb+index*0x9e3779b9)&0xffffffff
    n.run(p,147,seed,int(pilot),b'',76.8 if pilot else 307.2,notes)
    store_lessons(n,p)
def finish(n,p=ARCHIVE):
    wet,alphabet=inspect_raw(n,p)
    end=p/'finish.json'
    if not end.exists():
        save(end,dict(utc=now(),after=n.status(),sha=sha(wet),alphabet_sha=sha(alphabet)))
    print('final archive',get(end)['utc'],sha(wet),flush=True)
def perform_e(args):
    with Node() as n:
        if args==['seal']:seal(n)
        elif args==['pilot']:lessons(n,ARCHIVE/'qualification',True,16)
        elif args==['finish']:finish(n)
        elif args[0]=='recover':store_lessons(n,ARCHIVE/args[1])
        elif args[0]=='run':
            from judge28e import evaluate_e
            start=int(args[1]);end=int(args[2])
            ensure(0<=start<=end<16,'range')
            if start:ensure((ARCHIVE/('%02d'%(start-1))/'assessment.json').is_file(),'prior trial')
            for index in range(start,end+1):
                p=ARCHIVE/('%02d'%index)
                lessons(n,p,False,index)
                test=evaluate_e(p)
                save(p/'assessment.json',test)
                ensure(test['index']==index,'sequence')
                print('assessed',now(),test,flush=True)
            if end==15:finish(n)
        else:raise SystemExit('seal | pilot | run start last | recover name | finish')
if __name__=='__main__':perform_e(sys.argv[1:])
