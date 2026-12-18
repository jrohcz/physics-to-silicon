"""Finite proof for the persistent water states and active read-out.
These schedules were discovered AFTER the first selected terrain."""
from orbit import *
from collections import defaultdict
WAVES=RESULTS/'after'
TIMER={11:91,24:91}
REL={11:91,24:91,36:26,41:26}
SPLIT={11:53,20:53}
def records(groups):
    return [dict(first=t,period=len(states),fields=[observed(x) for x in states]) for t,states in groups]
def phase_words(states,sensor,length):
    return {''.join(str(int(states[(start+j)%len(states)][sensor]==1)) for j in range(length)) for start in range(len(states))}
def disjoint(words):
    return sum(len(x) for x in words)==len(set.union(*words))
def best_key(groups,wet):
    keys=(list(ks) for n in range(1,4) for ks in combinations(wet,n))
    for k in keys:
        if separates(groups,k,1,False):return k
    raise AssertionError('no readout with three sites')
def stop_field(terrain,weather,actions,steps):
    first=from_sky(terrain,weather)
    path=first[:]
    while len(path)<steps:
        path.append(lift(path[-1],actions.get(len(path))))
    return path
def perturb(groups,wet):
    dest=[min(group) for group in groups]
    bins=Counter();longest=0
    for j,g in enumerate(groups):
        for state in g:
            for i in wet:
                for p in (0,1,2,3):
                    if state[i]==p:continue
                    new=list(state);new[i]=p
                    start,q=orbit(tuple(new),0)
                    d=min(q)
                    label='same' if d==dest[j] else 'different' if d in dest else 'novel'
                    bins[label]+=1
                    if label=='same':longest=max(longest,start)
    return dict(counts=dict(bins),max_recovery=longest)
def probe(groups,e,steps=12):
    states=[lift(x,e) for g in groups for x in g]
    traces=[states]
    for _ in range(steps-1):
        states=[tick(w) for w in states]
        traces.append(states)
    return traces
def probe_all(sea,gs,include_diagnostics=True):
    endtable=[]
    full=[]
    for e in moves(sea):
        samples=probe(gs,e)
        endtable.append([[w for w in day] for day in samples])
        for sensor in BOARD:
            rows=[0]*16
            for width,day in enumerate(samples,1):
                for i,w in enumerate(day):rows[i]=rows[i]*2+int(w[sensor]==1)
                if width<2:continue
                responses=[set(rows[k:k+4]) for k in range(0,16,4)]
                if disjoint(responses):
                    full.append((e,sensor,width));break
    return full,endtable
def summary(sea):
    wet=[i for i in BOARD if sea>>i & 1]
    result=dict(terrain='%016x'%sea)
    t0=common(sea,TIMER)
    gs=[g for _,g in t0]
    ensure([len(g) for g in gs]==[10,4,8,1],'clock schedule')
    def words(width):
        return [set.union(*(phase_words(g,i,width) for i in wet)) for g in gs]
    ensure(disjoint(words(12)) and not disjoint(words(11)),'asynchronous reading')
    ensure(all(not disjoint([phase_words(g,i,11) for g in gs]) for i in wet),'any single site, 11')
    result['broadcast']=dict(cycles=records(t0),words_12=[sorted(x) for x in words(12)],
                        ambiguous_11=[sorted(a&b) for a,b in combinations(words(11),2) if a&b])
    t1=common(sea,SPLIT)
    hs=[g for _,g in t1]
    ensure(indistinguishable([hs[0],hs[3]]) and len({min(g) for g in hs})==4,'phase blindness')
    local=best_pair(sea,hs,True,True)
    ensure(local['width']==7,'two neighbors')
    result['split']=dict(cycles=records(t1),adjacent=local)
    t2=common(sea,REL)
    modes=[g for _,g in t2]
    ensure(len({min(g) for g in modes})==4 and set(map(len,modes))=={4},'different orbits')
    ensure(indistinguishable(modes) and all({w[i] for w in g}=={0,1,2,3} for i in wet for g in modes),'single site')
    ensure(all(all((w[i]+1)%4==g[(j+1)%4][i] for j,w in enumerate(g)) for i in wet for g in modes),'phase progression')
    key=best_key(modes,wet)
    ensure(key==[0,5,43],'first triple')
    relations=[]
    for g in modes:
        phases={((w[key[1]]-w[key[0]])%4,(w[key[2]]-w[key[0]])%4) for w in g}
        ensure(len(phases)==1,'fixed relative phase')
        relations.append(list(next(iter(phases))))
    counts=Counter(len({(v[a]-v[b])%4 for h in modes for v in h}) for a,b in combinations(wet,2))
    ensure(sum(counts.values())==1176 and max(counts)<=2,'pair bounds')
    result['relation']=dict(cycles=records(t2),key=list(map(coord,key)),deltas=relations,
                    differences={str(k):v for k,v in counts.items()},single_distortions=perturb(modes,wet))
    full,traces=probe_all(sea,modes)
    ensure((32,57,12) in full,'probe')
    day=traces[moves(sea).index(32)]
    front=[[ ''.join('1' if row[4*j+k][57]==1 else '0' for row in day) for k in range(4)] for j in range(4)]
    ensure(disjoint([set(x) for x in front]),'B8 responses')
    restored=0
    for i,w in enumerate(day[-1]):
        _,g=orbit(lift(w,32),0)
        restored+=min(g)==min(modes[i//4])
    result['touch']=dict(moves=len(traces),sites=64,successes=[list(q) for q in sorted(full,key=lambda t:t[2])],
                         b8=front,restored=restored)
    return result
if __name__=='__main__':
    s,_=scenery()
    report=summary(s)
    if '--save' in sys.argv:
        WAVES.mkdir(exist_ok=True)
        save(WAVES/'dynamics.json',report)
    for k in ('broadcast','split','relation','touch'):
        print(k,{key:value for key,value in report[k].items() if key not in ('cycles','words_12','b8')})
