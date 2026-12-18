"""Descriptive 28C analysis. Predict one and the same future after
different observation windows. Never supplies input to hardware."""
from judge28c import *
@lru_cache(maxsize=3)
def candidates(sea,endpoint):
    return [(i,j,past,tuple(form(a,b,2*endpoint)[endpoint:]),source_period(a,b))
            for i,j,past,a,b in templates(sea,endpoint)]
def select_prefix(sea,observed,n,t):
    # No outcome or observation from t onward is passed to the selection.
    ensure(len(observed)==t and 0<t<=n,'prefix size')
    goal=bits(observed)
    maximum=-1
    winner=None
    futures=set()
    for i,j,past,future,duration in candidates(sea,n):
        score=t-bin(goal^(past>>(n-t))).count('1')
        if score>maximum:
            winner=(i,j,future,duration)
            maximum=score;futures.clear()
        if score==maximum:futures.add(future)
    return maximum,winner,len(futures)
def analyze(p):
    cfg=get(p/'request.json')
    official=get(p/'assessment.json')
    n=official['n']
    sea=int(cfg['notes']['shore'],16)
    sign=cfg['notes']['from_inquiry']['sign']
    diary=(p/'clocks.bin').read_bytes()
    turns=list(struct.iter_unpack('<hh4B',diary[624:]))
    ensure(len(turns)==4*n,'turns')
    pending=[]
    for part in (0,1):
        observations=[r[-1] for r in turns[part*2*n:part*2*n+n]]
        for k in ([20] if n==20 else [20,40,60,120,240]):
            score,chosen,count=select_prefix(sea,observations[:k],n,k)
            pending.append((part,k,score,chosen,count))
    visits=list(struct.iter_unpack('<hh4B',(p/'visits.bin').read_bytes()[24:]))
    out=[]
    for part,k,score,chosen,count in pending:
        mode='regular' if official['shuffled_first']==part else 'shuffled'
        origin=official[mode]
        future=[r[2] for r in visits[part*2*n+n:part*2*n+2*n]]
        i,j,shape,period=chosen
        hits=sum(h==int(pred==sign) for pred,h in zip(shape,future))
        if k==n:
            ensure((i,j,hits,period,score)==(origin['first'],origin['second'],origin['correct'],
                                          origin['duration'],origin['hits']),'same end result')
            place=16+304*part+64
            ensure(bytes(shape)==diary[place:place+n],'same sealed future')
        out.append(dict(mode=mode,k=k,score=score,correct=hits,period=period,
                        exact_period=period==official['period'] if mode=='regular' else None,
                        futures=count,winner=[i,j]))
    return dict(block=p.name,records=out)
def prefixes():
    records=[analyze(CLOCKS/('%02d'%j)) for j in range(8)]
    stats=[]
    for k in (20,40,60,120,240):
        r=[v for t in records for v in t['records'] if v['k']==k]
        x=[v for v in r if v['mode']=='regular']
        y=[v for v in r if v['mode']=='shuffled']
        ensure(len(x)==len(y)==8,'length')
        stats.append(dict(k=k,regular=sum(v['correct'] for v in x),shuffled=sum(v['correct'] for v in y),
                          periods=sum(v['exact_period'] for v in x),
                          agree=sum(v['futures']==1 for v in x),control_agree=sum(v['futures']==1 for v in y)))
    return dict(digest=digest(ROOT/'DODATEK28C.md'),pilot=analyze(CLOCKS/'qualification'),
                counts=stats,records=records)
if __name__=='__main__':
    args=sys.argv[1:]
    if '--full' in args:
        data=prefixes()
        print(data['counts'])
        if '--save' in args:save(CLOCKS/'prefixes.json',data)
    else:
        print(analyze(CLOCKS/(args[0] if args else 'qualification')))
