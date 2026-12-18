from judge28 import Rand,profiles,decide,check_work,accuracy,check_log,hit,mean
from calendar_trial import *
from calendar_pool import pool,periodic_template,form,source_period,video,tick,encode,Counter
from functools import lru_cache
import math
def bits(values):
    return int(''.join(map(str,values)),2)
@lru_cache(maxsize=3)
def templates(sea,length):
    starts,wet=periodic_template(sea)
    # Independent exhaustive index of all observation words, never sent
    # to the M92p. A tie goes to the first physical origin in C order.
    entries=[]
    for a,top in starts.items():
        for b,bottom in wet.items():
            entries.append((top[0],bottom[0],bits(form(a,b,length)),a,b))
    return sorted(entries)
def best_clock(sea,past):
    goal=bits(past)
    top=-1
    winner=None
    for i,j,shape,moving,wet in templates(sea,len(past)):
        value=len(past)-bin(goal^shape).count('1')
        if value>top:
            top=value;winner=(i,j,moving,wet)
    i,j,moving,wet=winner
    bank=pool(sea)
    a,aa=bank[i];b,bb=bank[j]
    for _ in past:
        if a[59]==1:b=tick(b)
        a=tick(a)
    out=video(a,b,len(past))
    ensure(out==form(moving,wet,len(past)*2)[len(past):],'composed clock')
    return dict(first=i,second=j,origin_a=list(aa),origin_b=list(bb),hits=top,
                duration=source_period(moving,wet),water=(encode(a)+encode(b)).hex(),
                predictions=out)
def verify_coast(sea,seed,policy,pilot,climate_only,record):
    n=20 if pilot else 240
    length,count,mode,valid=struct.unpack_from('<4I',record)
    ensure(length==2*n and count==len(pool(sea)) and mode==policy and valid==1,'clock population')
    base=policy&255
    question=(policy>>8)&255
    reader=(policy>>16)&255
    table=profiles(sea)
    clocks=[]
    blocks=list(struct.iter_unpack('<hh4B',record[624:]))
    ensure(len(blocks)==4*n,'full schedule')
    for part in (0,1):
        choices=[]
        rain=Rand(seed,0,0x68d9531b)
        for t in range(length):
            if t%4==0:
                winds=[0,1,2,3]
                rain.shuffle(winds)
            w=winds[t%4]
            idx=part*length+t
            z0,z1=climate_only[idx]
            read=decide(table,reader,int(z0>0)+2*int(z1>0))
            expected=(z0,z1,w,decide(table,base,w),decide(table,question,w),read)
            ensure(expected==blocks[idx],'chronology')
            choices.append(read)
        result=best_clock(sea,choices[:n])
        header=16+part*304
        i,j,hits,lead=struct.unpack_from('<4I',record,header)
        ensure((i,j,hits)==(result['first'],result['second'],result['hits']),'winner')
        ensure(0<lead<=601000 and record[header+16:header+64].hex()==result['water'],'freeze point')
        ensure(list(record[header+64:header+64+n])==result['predictions'],'sealed weather')
        ensure(not any(record[header+64+n:header+304]),'empty tail')
        result['lead_us']=lead
        result['future_local']=sum(a==b for a,b in zip(choices[n:],result['predictions']))
        result['train_observations']=choices[:n]
        result['later_observations']=choices[n:]
        clocks.append(result)
    return blocks,clocks
def evaluate_c(p):
    cfg,v=check_log(p)
    ensure(cfg['notes']['plan']==digest(ROOT/'PLAN28C.md') and not cfg['payload'],'fixed 28C')
    ensure(cfg['op']==135 and v['kind']==5,'calendar')
    agent=observer()
    ensure(agent==cfg['notes']['from_inquiry'] and heredity(agent)==cfg['b']&0xffffff,'chosen reader')
    sea=int(cfg['notes']['shore'],16)
    ensure(sea==parse32((RESULTS/'evolution'/'census.bin').read_bytes())[1],'lineage')
    pilot=bool(cfg['b']>>24)
    n=20 if pilot else 240
    x=samples(p,0);y=samples(p,1)
    ensure(len(x)==len(y)==4*n*96,'day length')
    local=[(hit(x,t+27),hit(x,t+75)) for t in range(0,len(x),96)]
    blocks,selected=verify_coast(sea,cfg['a'],heredity(agent),pilot,local,(p/'clocks.bin').read_bytes())
    # Only now open the visitor's sealed schedule.
    external=(p/'visits.bin').read_bytes()
    m,period,phase,shuffled_first,index,valid=struct.unpack_from('<6I',external)
    ensure(m==2*n and period in (24,36,48,60) and phase<period and shuffled_first<2 and valid==1,'outer clock')
    remote=list(struct.iter_unpack('<hh4B',external[24:]))
    ensure(len(remote)==4*n,'complete external log')
    from_shore=[];read_sky=[];from_sky=[];read_shore=[]
    for j,row in enumerate(remote):
        pos=96*j
        first,second,active,preference,hot1,hot2=row
        ensure(first==hit(y,pos+3) and second==hit(y,pos+51),'local sky')
        a=int((first>0)==preference) if active else preference
        b=int((second>0)==preference) if active else preference
        ensure((a,b)==(hot1,hot2),'weather response')
        d0,d1,_,act0,act1,_=blocks[j]
        from_shore.extend([act0,act1]);read_sky.extend([first,second])
        from_sky.extend([a,b]);read_shore.extend([d0,d1])
        for offset,gesture in [(0,act0),(48,act1)]:check_work(x,pos+offset,gesture)
        for offset,gesture in [(24,a),(72,b)]:check_work(y,pos+offset,gesture)
        ensure(not any(r[3] for r in x[pos+24:pos+48]+x[pos+72:pos+96]),'shore listening')
        ensure(not any(r[3] for r in y[pos:pos+24]+y[pos+48:pos+72]),'sky listening')
    timeline=[int((j+phase)%period<period//2) for j in range(2*n)]
    report=dict(index=index,period=period,phase=phase,shuffled_first=shuffled_first,n=n,source=agent['index'],
                from_shore=accuracy(from_shore,read_sky),from_sky=accuracy(from_sky,read_shore),
                max_delay_us=max(v['late'],v['late2']),min_margin=min(dts(r[0]) for s in (x,y) for r in s),
                joules=round(x[-1][2]/2**v['esu'],4),seconds=v['elapsed'])
    for part,chosen in enumerate(selected):
        active=[r[2] for r in remote[part*m:(part+1)*m]]
        if part==shuffled_first:ensure(timeline==active,'clock sequence')
        for sl in [slice(0,n),slice(n,2*n)]:
            ensure(sum(active[sl])==sum(timeline[sl]),'matched shuffled sky')
        raw_prediction=chosen.pop('predictions')
        pred=[int(bit==agent['sign']) for bit in raw_prediction]
        chosen['correct']=sum(x==y for x,y in zip(pred,active[n:]))
        chosen['near_clock_phase']=None
        if not pilot and chosen['duration']==period:
            # Positive shift means the forecast appears that many ticks ahead.
            shifted=[d for d in range(-period//2,period//2) if all(
                pred[t]==int((t+n+phase+d)%period<period//2) for t in range(n))]
            if shifted:chosen['near_clock_phase']=shifted[0]
        chosen['train_detections']=sum((b==agent['sign'])==y for b,y in zip(chosen.pop('train_observations'),active[:n]))
        chosen['future_detections']=sum((b==agent['sign'])==y for b,y in zip(chosen.pop('later_observations'),active[n:]))
        report['regular' if part==shuffled_first else 'shuffled']=chosen
    return report
def stats_c(rows):
    n=sum(r['n'] for r in rows)
    a=sum(r['regular']['correct'] for r in rows)
    b=sum(r['shuffled']['correct'] for r in rows)
    periods=sum(r['regular']['duration']==r['period'] for r in rows)
    zero=sum(r['regular']['near_clock_phase']==0 for r in rows)
    return dict(pairs=len(rows),n=n,hits=[a,b],rates=[a/n,b/n],periods=periods,phase_aligned=zero,
        earliest_margin=min(r[k]['lead_us'] for r in rows for k in ('regular','shuffled')),
        passed=len(rows)==8 and a/n>=.9 and .4<=b/n<=.6 and (a-b)/n>.30 and periods>=6)
def batch_c():
    rows=[]
    for j in range(8):
        p=CLOCKS/('%02d'%j)
        item=evaluate_c(p)
        ensure(item==get(p/'assessment.json') and item['index']==j,'saved report')
        rows.append(item)
    ensure(sum(r['shuffled_first'] for r in rows)==4,'order balancing')
    ensure(Counter(r['period'] for r in rows)==Counter({24:2,36:2,48:2,60:2}),'length sampling')
    return dict(result=stats_c(rows),records=rows)
if __name__=='__main__':
    if '--full' in sys.argv:
        report=batch_c()
        print(report['result'])
        if '--save' in sys.argv:save(CLOCKS/'series.json',report)
    elif '--partial' in sys.argv:
        rows=[get(p) for p in sorted(CLOCKS.glob('[0-9][0-9]/assessment.json'))]
        if rows: print(stats_c(rows),rows[-1])
    else:
        z=evaluate_c(CLOCKS/'qualification')
        print(z)
        if '--save' in sys.argv:save(CLOCKS/'qualification'/'assessment.json',z)
