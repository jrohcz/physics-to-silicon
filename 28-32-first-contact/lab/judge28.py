"""Independent replay. The learner reconstruction receives local thermometer
sums and a shoreline. No visitor law, reply schedule or CPU package values."""
from contact import *
from checksensors import check_log,hit
from water import outputs
from statistics import mean
from functools import lru_cache
import math
@lru_cache(maxsize=3)
def profiles(sea):
    return outputs(sea)
class Rand:
    def __init__(self,seed,part,salt):
        self.x=(seed^(0xa6097a31 if part else 0xbb71e5d7)^salt) or 0x9b3c1517
    def rand(self,n):
        x=self.x
        x^=(x<<13)&0xffffffff
        x^=x>>17
        x^=(x<<5)&0xffffffff
        self.x=x
        return x%n
    def shuffle(self,items):
        for i in reversed(range(1,len(items))):
            j=self.rand(i+1)
            items[i],items[j]=items[j],items[i]
def winds(seed,part,pilot):
    rng=Rand(seed,part,0x126afa90)
    seq=[]
    for repeat,groups in [(1,8 if pilot else 97),(2,1 if pilot else 8)]:
        for _ in range(groups):
            group=list(range(4));rng.shuffle(group)
            seq.extend(k for k in group for _ in range(repeat))
    return seq
def decide(values,edge,wind):
    return (values[edge]>>wind)&1
def replay(sea,seed,pilot,climate_only):
    values=profiles(sea)
    ensure(len(values)==45 and len(set(values.values()))==16,'material responses')
    log=[];winners=[]
    for part in range(2):
        weather=winds(seed,part,pilot)
        g=Rand(seed,part,0x174c7be3)
        scores=dict.fromkeys(values,0)
        team=sorted(values)
        g.shuffle(team)
        pos=0
        def play(e,role):
            nonlocal pos
            w=weather[pos]
            delta=climate_only[len(log)]
            log.append((w,e,role,decide(values,e,w),delta))
            pos+=1
            return int(delta>0)
        stages=[(8,1)] if pilot else [(45,1),(16,1),(8,2),(4,3),(2,4)]
        for stage,(n,laps) in enumerate(stages):
            team=team[:n]
            for _ in range(laps):
                g.shuffle(team)
                for e in team:
                    for _ in range(4):scores[e]+=play(e,stage)
            g.shuffle(team)
            team.sort(key=lambda e:-scores[e])
        winner=team[0]
        winners.append(winner)
        while pos<len(weather):
            w=weather[pos]
            flip=g.rand(2)
            others=[e for e in sorted(values) if decide(values,e,w)!=decide(values,winner,w)]
            other=others[g.rand(len(others))]
            for role in (flip,1-flip):
                play(other if role else winner,5+role)
    return winners,log
def check_work(stream,start,early):
    begin=3 if early else 15
    for j in range(24):
        ensure(bool(stream[start+j][3])==(begin<=j<begin+3),'unexpected activity')
def contrast(part):
    yields=[[int(d[4]>0) for d in part if d[2]==role] for role in (5,6)]
    return dict(chosen=sum(yields[0]),contrary=sum(yields[1]),pairs=len(yields[0]),
                effect=mean(yields[0])-mean(yields[1]))
def accuracy(expected,observed):
    return [sum(int(v==(z>0) and z!=0) for v,z in zip(expected,observed)),observed.count(0),len(expected)]
def evaluate(p):
    cfg,v=check_log(p)
    ensure(cfg['notes']['plan']==digest(ROOT/'PLAN28.md') and not cfg['payload'],'fixed protocol')
    ensure(cfg['op']==128 and cfg['b'] in [0,1] and v['kind']==3,'operation')
    sea=int(cfg['notes']['shore'],16)
    ensure(sea==parse32((RESULTS/'evolution'/'census.bin').read_bytes())[1],'lineage')
    pilot=bool(cfg['b'])
    half=40 if pilot else 452
    x=samples(p,0);y=samples(p,1)
    ensure(len(x)==len(y)==half*96,'day count')
    local=[hit(x,t+27,5) for t in range(0,len(x),48)]
    remote=[hit(y,t+3,5) for t in range(0,len(y),48)]
    sh,shore=info(p,'inhabitants')
    ah,sky=info(p,'visitor')
    wins,events=replay(sea,cfg['a'],pilot,local)
    ensure(sh==(half,*wins,45) and events==shore,'choices from local observations')
    n,law,index,ok=ah
    ensure(n==half and law<16 and ok==1,'visitor readiness')
    for day,(w,e,role,early,d) in enumerate(events):
        k=day*48
        live=int((remote[day]>0)==bool((law>>w)&1))
        answer=live if day<half else sky[day-half][3]
        ensure(sky[day]==(w,255,7+int(day>=half),answer,remote[day]),'visitor response')
        check_work(x,k,early)
        check_work(y,k+24,answer)
        ensure(not any(t[3] for t in x[k+24:k+48]+y[k:k+24]),'resting receiver')
    ensure([r[3] for r in sky[:half]]==[r[3] for r in sky[half:]],'not identical replay')
    replies=[r[3] for r in sky]
    masks=[profiles(sea)[e] for e in wins]
    return dict(index=index,law=law,winners=wins,masks=masks,
                match=[int(m==law) for m in masks],
                correct_inputs=[4-bin(m^law).count('1') for m in masks],
                from_shore=accuracy([r[3] for r in shore],remote),
                from_sky=accuracy(replies,local),
                live=contrast(shore[:half]),echo=contrast(shore[half:]),
                min_margin=min(dts(r[0]) for s in (x,y) for r in s),
                max_delay_us=max(v['late'],v['late2']),
                joules=round(x[-1][2]/2**v['esu'],4),seconds=v['elapsed'])
def stats(items):
    def effect(k):return mean(r[k]['effect'] for r in items)
    def channel(k):return [sum(r[k][j] for r in items) for j in range(3)]
    y=sum(r['match']==[1,0] for r in items)
    n=sum(r['match']==[0,1] for r in items)
    p=sum(math.comb(y+n,k) for k in range(y,y+n+1))/2**(y+n)
    main=[sum(r['match'][j] for r in items) for j in range(2)]
    rates=[sum(r['correct_inputs'][j] for r in items) for j in range(2)]
    return dict(blocks=len(items),matched=main,inputs=rates,paired=[y,n],p=p,
                live=effect('live'),echo=effect('echo'),
                from_shore=channel('from_shore'),from_sky=channel('from_sky'),
                min_margin=min(r['min_margin'] for r in items),
                max_late=max(r['max_delay_us'] for r in items),
                passed=len(items)==16 and main[0]>=11 and p<.025 and effect('live')>.40 and abs(effect('echo'))<.15)
def series():
    data=[]
    for j in range(16):
        p=BANK/('%02d'%j)
        item=evaluate(p)
        ensure(item==get(p/'assessment.json') and item['index']==j,'saved report')
        data.append(item)
    ensure(sorted(r['law'] for r in data)==list(range(16)),'law coverage')
    return dict(result=stats(data),records=data)
if __name__=='__main__':
    if '--full' in sys.argv:
        report=series()
        print(report['result'])
        if '--save' in sys.argv:save(BANK/'series.json',report)
    elif '--partial' in sys.argv:
        a=[get(p) for p in sorted(BANK.glob('[0-9][0-9]/assessment.json'))]
        if a: print(stats(a))
        print('last',a[-1] if a else 'none yet')
    else:
        z=evaluate(BANK/'qualification')
        print(z)
        if '--save' in sys.argv:save(BANK/'qualification'/'assessment.json',z)
