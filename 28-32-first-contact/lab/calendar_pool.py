"""Material clocks: no period is an argument of the growth function.
A leading wave passing D8 advances a second body of water by one tick."""
from orbit import *
from functools import lru_cache
from collections import defaultdict
@lru_cache(maxsize=3)
def pool(sea):
    starts={}
    for e in moves(sea):
        for j in range(4):
            w=future(from_sky(sea,j)[-1],e)[-1]
            for t in range(20,112):
                w=tick(w)
                if t>=96 and max(w)>0:
                    starts.setdefault(w,(e,j,t))
    return list(starts.items())

def pulse(pair):
    first,second=pair
    return (tick(first),tick(second) if first[MOUTH]==1 else second)
def video(first,second,steps):
    result=[]
    p=(first,second)
    for i in range(steps):
        result.append(int(p[1][MOUTH]>0))
        p=pulse(p)
    return result
def periodic_template(sea):
    components=pool(sea)
    # This is an analysis of actually recurrent states; not firmware
    # instruction data. Compress identical local observations for auditing.
    a={};b={}
    for i,(w,origin) in enumerate(components):
        start,cycle=orbit(w,0)
        ensure(start==0,'still in transit')
        edge=tuple(int(u[MOUTH]==1) for u in cycle)
        wet=tuple(int(u[MOUTH]>0) for u in cycle)
        def reduce_period(s):
            return next(s[:k] for k in range(1,len(s)+1) if len(s)%k==0 and s==s[:k]*(len(s)//k))
        a.setdefault(reduce_period(edge),[]).append(i)
        b.setdefault(reduce_period(wet),[]).append(i)
    return a,b

def form(signals,wet,n):
    t=0;out=[]
    for j in range(n):
        out.append(wet[t%len(wet)])
        t+=signals[j%len(signals)]
    return out
def source_period(signals,wet):
    # Bound from the return of both phases; check all divisors directly.
    period=len(signals)*len(wet)//gcd(sum(signals),len(wet))
    series=form(signals,wet,period)
    return next(d for d in range(1,period+1) if not period%d and series[:d]*(period//d)==series)
def catalogue(sea):
    bank=pool(sea)
    a,b=periodic_template(sea)
    repertoire=Counter();square=defaultdict(set)
    for s,xs in a.items():
        for w,ys in b.items():
            n=source_period(s,w)
            repertoire[n]+=len(xs)*len(ys)
            row=tuple(form(s,w,n))
            if n>1 and sum(row)*2==n and sum(row[i]!=row[i-1] for i in range(n))==2:
                square[n].add(row)
    ensure(sum(repertoire.values())==len(bank)**2,'number of clocks')
    return dict(starters=len(bank),pairs=len(bank)**2,starts=len(a),observations=len(b),
                periods={str(k):v for k,v in sorted(repertoire.items())},
                half_cycles={str(k):len(v) for k,v in sorted(square.items())})
if __name__=='__main__':
    sea,_=scenery()
    params=catalogue(sea)
    print(params)
    if '--save' in sys.argv:save(RESULTS/'material-clocks.json',params)
