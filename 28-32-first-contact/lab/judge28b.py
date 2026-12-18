from inquire import *
from judge28 import Rand,profiles,decide,check_work,accuracy,check_log,hit,math,mean
from collections import Counter

def replay_b(sea,founder,seed,pilot,climate_only):
    values=profiles(sea)
    actions=sorted(values)
    candidates=actions[:]
    rng=Rand(seed,0,0x68f13f93)
    rain=Rand(seed,1,0x16b95a03)
    rng.shuffle(candidates)
    order=[0,1]*(1 if pilot else 8)
    rng.shuffle(order)
    totals={e:{s:0 for s in actions} for e in actions}
    log=[]
    def group(question,stage):
        winds=[0,1,2,3]*2
        rain.shuffle(winds)
        for w in winds:
            c0,c1,c2=climate_only[len(log)]
            seen=int(c0>0)+2*int(c1>0)
            votes=sum(decide(values,s,seen)<<j for j,s in enumerate(actions))
            if stage<3:
                for s in actions:
                    totals[question][s]+=int(decide(values,s,seen)==int(c2>0))
            log.append((votes,c0,c1,c2,w,question,stage,decide(values,founder,w),decide(values,question,w),0))
    rounds=[(2,1)] if pilot else [(45,1),(6,2),(2,3)]
    for stage,(n,laps) in enumerate(rounds):
        candidates=candidates[:n]
        rng.shuffle(candidates)
        for q in candidates:
            for _ in range(laps):group(q,stage)
        rng.shuffle(candidates)
        candidates.sort(key=lambda q:-max(totals[q].values()))
    winner=candidates[0]
    readers=actions[:]
    rng.shuffle(readers)
    reader=max(readers,key=lambda s:totals[winner][s])
    for repeat in order:group(founder if repeat else winner,3+repeat)
    return (len(log),founder,winner,reader,totals[winner][reader],1),log

def evaluate_b(p):
    cfg,v=check_log(p)
    ensure(cfg['notes']['plan']==digest(ROOT/'PLAN28B.md') and not cfg['payload'],'fixed inquiry')
    ensure(cfg['op']==133 and v['kind']==4,'operation')
    sea=int(cfg['notes']['shore'],16)
    ensure(sea==parse32((RESULTS/'evolution'/'census.bin').read_bytes())[1],'lineage')
    base=cfg['b']&127
    pilot=bool(cfg['b']>>7)
    n=32 if pilot else 632
    x=samples(p,0);y=samples(p,1)
    ensure(len(x)==len(y)==n*144,'length')
    data=(p/'questions.bin').read_bytes()
    actual=struct.unpack_from('<6I',data)
    records=list(struct.iter_unpack('<QI3h6B',data[24:]))
    other=(p/'weather.bin').read_bytes()
    count,sign,idx,valid=struct.unpack_from('<4I',other)
    remote=list(struct.iter_unpack('<hh4B',other[16:]))
    ensure(count==n==len(records)==len(remote) and sign in (0,1) and valid==1,'weather metadata')
    values=profiles(sea)
    ensure((pilot and idx==0xffffffff) or (not pilot and idx<16 and founders(sea)[idx]==base),'founder')
    local=[tuple(hit(x,k+t,5) for t in (27,75,123)) for k in range(0,n*144,144)]
    header,log=replay_b(sea,base,cfg['a'],pilot,local)
    ensure(header==actual,'winner and selection')
    ensure([r[:1]+r[2:] for r in records]==log,'all forecasts and actions from local observations')
    lead=min(r[1] for r in records)
    ensure(lead>0 and max(r[1] for r in records)<=601000,'committed before climate')
    for s in range(0,n,8):
        ensure(Counter(row[2:4] for row in remote[s:s+8])==Counter({(a,b):2 for a in range(2) for b in range(2)}),'balanced latent states')
        ensure(Counter(r[5] for r in records[s:s+8])==Counter({i:2 for i in range(4)}),'balanced public conditions')
    reports={3:[],4:[]}
    from_shore=[];read_sky=[];from_sky=[];read_shore=[]
    active_reactions=0
    q=sorted(values).index(header[3])
    for j in range(n):
        pos=144*j
        first,second,active,preference,hot1,hot2=remote[j]
        ensure(first==hit(y,pos+3) and second==hit(y,pos+51),'listener readout')
        a=int((first>0)==preference) if active else preference
        b=int((second>0)==preference) if active else preference
        c=int(active==sign)
        ensure((a,b)==(hot1,hot2),'response or preset')
        votes,_,d0,d1,d2,w,e,role,act0,act1,_=records[j]
        from_shore.extend([act0,act1]);read_sky.extend([first,second])
        from_sky.extend([a,b,c]);read_shore.extend([d0,d1,d2])
        for offset,gesture in [(0,act0),(48,act1)]:
            check_work(x,pos+offset,gesture)
        for offset,gesture in [(24,a),(72,b),(120,c)]:
            check_work(y,pos+offset,gesture)
        ensure(not any(r[3] for r in x[pos+24:pos+48]+x[pos+72:pos+144]),'shore listening')
        ensure(not any(r[3] for r in y[pos:pos+24]+y[pos+48:pos+72]+y[pos+96:pos+120]),'quiet sky')
        if role>=3:
            answer=(votes>>q)&1
            reports[role].append((answer==c,answer==int(d2>0),act0!=act1,active))
    def summarize(rows):
        ensure(len(rows)==(8 if pilot else 64),'trials')
        return [sum(c) for c in zip(*rows)]
    m0,m1,m2=[values[e] for e in header[1:4]]
    return dict(index=idx,sign=sign,founder=base,question=header[2],reader=header[3],train=header[4],
                profiles=[m0,m1,m2],complement=int(m0^m1==15),
                exact_reader=int(m2==(6 if sign else 9)),
                experiment=summarize(reports[3]),repeat=summarize(reports[4]),
                from_shore=accuracy(from_shore,read_sky),from_sky=accuracy(from_sky,read_shore),
                min_margin=min(dts(r[0]) for s in (x,y) for r in s),
                max_delay_us=max(v['late'],v['late2']),min_lead_us=lead,
                joules=round(x[-1][2]/2**v['esu'],4),seconds=v['elapsed'])
def stats_b(rows):
    def column(k,j):return sum(r[k][j] for r in rows)
    def sums(k):return [column(k,i) for i in range(4)]
    def chan(k):return [column(k,i) for i in range(3)]
    test,repeat=sums('experiment'),sums('repeat')
    n=len(rows)*64
    a,b=test[0]/n,repeat[0]/n
    pos=sum(r['experiment'][0]>r['repeat'][0] for r in rows)
    neg=sum(r['experiment'][0]<r['repeat'][0] for r in rows)
    p=sum(math.comb(pos+neg,j) for j in range(pos,pos+neg+1))/2**(pos+neg)
    return dict(n=len(rows),arms=n,experiment=test,repeat=repeat,correct_rates=[a,b],
                paired=[pos,neg],p=p,all_questions=sum(r['complement'] for r in rows),
                all_readers=sum(r['exact_reader'] for r in rows),
                both=sum(r['complement']*r['exact_reader'] for r in rows),
                from_shore=chan('from_shore'),from_sky=chan('from_sky'),
                min_lead_us=min(r['min_lead_us'] for r in rows),
                min_margin=min(r['min_margin'] for r in rows),
                passed=len(rows)==16 and a>=.78 and .4<=b<=.6 and a-b>.24 and p<.025)
def batch_b():
    rows=[]
    for j in range(16):
        p=INQUIRY/('%02d'%j)
        item=evaluate_b(p)
        ensure(item==get(p/'assessment.json') and item['index']==j,'saved report')
        rows.append(item)
    ensure(sum(r['sign'] for r in rows)==8,'balanced forecast direction')
    return dict(result=stats_b(rows),records=rows)
if __name__=='__main__':
    if '--full' in sys.argv:
        report=batch_b()
        print(report['result'])
        if '--save' in sys.argv:save(INQUIRY/'series.json',report)
    elif '--partial' in sys.argv:
        rows=[get(p) for p in sorted(INQUIRY.glob('[0-9][0-9]/assessment.json'))]
        if rows: print(stats_b(rows),rows[-1])
    else:
        z=evaluate_b(INQUIRY/'qualification')
        print(z)
        if '--save' in sys.argv:save(INQUIRY/'qualification'/'assessment.json',z)
