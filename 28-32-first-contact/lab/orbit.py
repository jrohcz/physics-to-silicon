"""Post-selection recurrence check, independent of the bit-parallel code."""
from questions32 import *
from math import gcd
from functools import reduce
from itertools import combinations
def lift(field,e=None):
    if e is None:return tick(field)
    a,b=ends(e)
    if field[a]>=0:a,b=b,a
    assert field[a]==-1 and field[b]>=0
    f=list(field);f[a]=0;f[b]=-1
    return tick(f,a)
def orbit(field,start):
    first={}
    while field not in first:
        first[field]=start+len(first)
        field=tick(field)
        ensure(len(first)<=10000,'unbounded diagnostic')
    entry=first[field]
    return entry,tuple(first)[entry-start:]
def round_trip(sea,weather,schedule):
    field=from_sky(sea,weather)[-1]
    path=[]
    for t in range(11,max(schedule)+1):
        field=lift(field,schedule.get(t))
        path.append(field)
    start,period=orbit(field,max(schedule))
    return start,period
def common(sea,schedule):
    return [round_trip(sea,j,schedule) for j in range(4)]
def sequence(g,i):
    a=tuple(w[i] for w in g)
    return min(a[j:]+a[:j] for j in range(len(a)))
def indistinguishable(groups):
    return all(len({sequence(g,i) for g in groups})==1 for i in BOARD)
def codes(g,sites,width,binary):
    return {tuple(int(g[(t+d)%len(g)][i]==1) if binary else g[(t+d)%len(g)][i]
                  for d in range(width) for i in sites) for t in range(len(g))}
def separates(groups,sites,width,binary):
    hist=[codes(g,sites,width,binary) for g in groups]
    return len(set.union(*hist))==sum(map(len,hist))
def best_pair(sea,groups,adjacent=True,binary=True):
    wet=[i for i in BOARD if sea>>i & 1]
    pairs=[p for p in combinations(wet,2) if not adjacent or p[1] in NEAR[p[0]]]
    for width in range(1,2*max(map(len,groups))+1):
        matched=[p for p in pairs if separates(groups,p,width,binary)]
        if matched:return dict(width=width,pairs=[list(p) for p in matched])
    return None
def scan(sea,first=11,stop=47):
    hist=Counter();examples={}
    starts=[from_sky(sea,j)[-1] for j in range(4)]
    for _ in range(11,first):starts=[tick(w) for w in starts]
    for e in moves(sea):
        states=[lift(w,e) for w in starts]
        for t in range(first+1,stop+1):
            groups=[orbit(lift(w,e),t)[1] for w in states]
            size=len(set(min(g) for g in groups))
            ps=tuple(len(g) for g in groups)
            cnt=len(set(ps));category=(size,cnt)
            hist[category]+=1
            if size==4 and (category not in examples or (cnt==1 and indistinguishable(groups))):
                examples[category]=(e,move_name(sea,e),first,t,list(ps))
            states=[tick(w) for w in states]
    return sorted(hist.items()),examples
if __name__=='__main__':
    sea,_=scenery()
    schedule={11:53,20:53}
    cyc=common(sea,schedule)
    states=[g for _,g in cyc]
    print('cycles',[(t,len(g)) for t,g in cyc])
    print('BB vs FF all sites equivalent?',indistinguishable([states[0],states[3]]))
    print('read',best_pair(sea,states,True,True))
    if '--scan' in sys.argv:print(scan(sea))
