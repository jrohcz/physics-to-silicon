from rhythm import *
from statistics import mean

def check_log(p):
    cfg=get(p/'request.json')
    report=get(p/'receipt.json')
    v=report['after']
    ensure(v['job']==cfg['job']==report['readback']['job'] and cfg['before']['key']==v['key']==report['readback']['key'],'run id')
    ensure(v['sent']==v['returned'] and v['late']<5000 and v['late2']<5000 and not (v['cut'] or v['cut2'] or v['flags']),'schedule')
    ensure(v['n']==v['n2']==round(cfg['seconds']*40),'schedule length')
    ensure(abs(v['elapsed']-cfg['seconds']-.1)<.01,'elapsed time')
    ensure(v['remote_id']==2 and v['topology']==2 and v['bsp']==0 and not v['launch'],'processors')
    ensure(cfg['image_sha']==get(BUILD/cfg['image']/'build.json')['sha256'],'image identifier')
    for ap in [0,1]:
        stream=samples(p,ap)
        ensure(len(stream)==v['n'],'samples')
        for c,h,_,_,_,x,y,stop,_ in stream:
            ensure(c>>31 and not ((c|h)&0x15) and min(dts(c),dts(h))>=25 and not stop and min(x,y)>=5*25,'DTS')
    return cfg,v

def load_pilot(name):
    p=RESULTS/name
    cfg,v=check_log(p)
    schedule=bytes.fromhex(cfg['payload'])
    ensure(schedule==bytes(map(int,cfg['notes']['slots'])),'schedule')
    series=[samples(p,k) for k in (0,1)]
    for k,data in enumerate(series):
        for i,row in enumerate(data):
            on=schedule[i//cfg['a']]==(k+1)
            ensure(bool(row[3])==on,'work without pulse')
    return schedule,cfg['a'],v,series

def power_pilot(name):
    seq,w,v,data=load_pilot(name)
    out={}
    for mode in sorted(set(seq)):
        meter=[]
        for i,m in enumerate(seq):
            if m!=mode:continue
            chunk=data[0][i*w:(i+1)*w]
            meter.append(((chunk[-1][2]-chunk[0][2])&0xffffffff)/2**v['esu']/((w-1)*.025))
        out[str(mode)]=round(mean(meter),5)
    return dict(power_package_w=out,minimum_dts=min(dts(r[0]) for stream in data for r in stream))

def attend(stream,start,index):
    return sum(stream[start+d][index] for d in (1,2,3))
def hit(stream,start,index=5):
    # Positive if the first of two observation windows was warmer.
    return attend(stream,start+12,index)-attend(stream,start,index)

def classify(name,seed):
    seq,w,v,traces=load_pilot(name)
    pairs=plan(seed)
    ensure(seq==bytes(map(int,slots(pairs))) and w==3,'validation plan')
    report={}
    for sender in (0,1):
        for idx in (5,6):
            slopes=[]
            for j,comb in enumerate(pairs):
                bit=comb[sender]
                offset=48*j+3+24*sender
                delta=hit(traces[1-sender],offset,idx)
                slopes.append(delta*(-1 if bit else 1))
            report[str(sender)+('local' if idx==5 else 'shared')]=dict(correct=sum(z>0 for z in slopes),
                            ties=slopes.count(0),mean=round(mean(slopes)/15,5),n=len(slopes))
    return report
def analyze():
    all_data={name:power_pilot(name) for name in ['rest','ripples','cool','short']}
    for name,key in [('tune',91971),('blind1',174721),('blind2',881297)]:
        all_data[name]=classify(name,key)
    for way in ['0local','1local']:
        ensure(sum(all_data[name][way]['correct'] for name in ['blind1','blind2'])>=108,'sensor decision')
    return all_data
if __name__=='__main__':
    data=analyze()
    if '--save' in sys.argv:save(RESULTS/'calibration.json',data)
    for k,r in data.items():print(k,r)
