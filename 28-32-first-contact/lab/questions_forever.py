"""Independent verification of every observation in 32C.
Here a bit identifies a DIFFERENT HISTORY, PHASE AND QUESTION on one site.
The firmware uses bits to identify different sites within one ripple.
Phases here are ordinary binary pairs, with explicit four-neighbor lists.
A third, scalar implementation checks individual readings."""
from wakes import *
from array import array
from functools import lru_cache
import subprocess as sp,tempfile
FOREVER=RESULTS/'late'
NWORD=2**14-2
ALL_BYTES=64+49*NWORD*40
VOCAB={sum(15<<(4*k) for k in range(4) if j>>k &1):j for j in range(16)}
def sites(sea):
    return [(e,f) for e,f in combinations(moves(sea),2) if direction(sea,e)[0]==direction(sea,f)[0]]
def memory_phases(sea):
    start=[]
    for j in range(4):
        path=stop_field(sea,j,REL,59)
        ensure(path[54]==path[58],'not periodic')
        start.extend(path[54:58])
    return start
def binary_worlds(states):
    return tuple([sum(1<<j for j,v in enumerate(states) if v[i]>=0 and (v[i]>>k)&1)
                  for i in BOARD] for k in (0,1))
def advance_cells(ab,wet,rain=None):
    a,b=ab
    front=[x & ~y for x,y in zip(a,b)]
    left=[];right=[]
    for place,neighbors in enumerate(NEAR):
        use=wet[place]
        if not use:
            left.append(0);right.append(0)
            continue
        x,y=a[place],b[place]
        inc=rain.get(place,0) if rain else 0
        for other in neighbors:inc|=front[other]
        left.append(((inc & ~(x|y)) | (y & ~x)) & use)
        right.append((x^y) & use)
    return left,right
def fork(ab,sea,rock,west,south,width):
    # First half tries one edge, second half tries the other. Reverse
    # indices are used at readback since the first choice varies fastest.
    low=(1<<width)-1
    high=low<<width
    full=low|high
    base=[full if sea>>i & 1 else 0 for i in BOARD]
    during=base[:]
    during[rock],during[west],during[south]=full,high,low
    spread=tuple([v|v<<width for v in group] for group in ab)
    for v in spread:
        v[west]&=high;v[south]&=low
    outbound=advance_cells(spread,during,{rock:full})
    for v in outbound:v[rock]=0
    return advance_cells(outbound,base,{west:low,south:high}),base
@lru_cache(maxsize=13)
def reversed_codes(depth):
    return [int(format(i,'0%db'%depth)[::-1],2) for i in range(1<<depth)]
def fields(sea,pair,states):
    rock,u=direction(sea,pair[0])
    other,v=direction(sea,pair[1])
    ensure(rock==other,'two edges on different stones')
    root=binary_worlds(states)
    for depth in range(1,14):
        root,base=fork(root,sea,rock,u,v,8<<depth)
        now=root
        for delay in range(20):
            crest=now[0][MOUTH]&~now[1][MOUTH]
            val=array('H',crest.to_bytes(2<<depth,'little'))
            if sys.byteorder!='little':val.byteswap()
            yield depth,delay,array('H',(val[k] for k in reversed_codes(depth)))
            if delay<19:now=advance_cells(now,base)
def header(data):
    ensure(len(data)==ALL_BYTES,'volume length')
    magic,n,complete,best,lo,hi,width,delay=struct.unpack_from('<8I',data)
    ensure(magic==0x32304c51 and n==49*NWORD and best==16,'device vocabulary')
    return dict(total=n,complete=complete,best=best,edges=[lo,hi],length=width,delay=delay,
                words=list(struct.unpack_from('<16H',data,32)))
def scan(data,verify=True,progress=False):
    found=header(data)
    sea,_=scenery()
    pairs=sites(sea)
    ensure(len(pairs)==49,'pair count')
    phases=memory_phases(sea)
    results=[];perstone={}
    max_each=[0]*13
    all_complete=[]
    best_for_all=0
    count=0
    packed=array('H',data[64:])
    if sys.byteorder!='little':packed.byteswap()
    for i,pair in enumerate(pairs):
        entry=[0]*13
        if verify:source=fields(sea,pair,phases)
        for k in range(1,14):
            pos=(i*NWORD+2**k-2)*20
            for t in range(20):
                current=packed[pos+t:pos+t+20*(1<<k):20]
                if verify:
                    depth,delay,external=next(source)
                    ensure((depth,delay)==(k,t) and external==current,('different shore',i,pair,k,t))
                count+=len(current)
                values={j for j in set(current) if j in VOCAB}
                n=len(values)
                entry[k-1]=max(entry[k-1],n)
                max_each[k-1]=max(max_each[k-1],n)
                best_for_all=max(best_for_all,n)
                if n==16:
                    words=[0]*16
                    counts=[0]*16
                    for raw,mask in VOCAB.items():
                        words[mask]=current.index(raw)
                        counts[mask]=current.count(raw)
                    all_complete.append(dict(edges=list(pair),length=k,delay=t,words=words,
                                             counts=counts,dependent=2**k-sum(counts)))
        site=coord(direction(sea,pair[0])[0])
        perstone[site]=max(perstone.get(site,0),max(entry))
        results.append(dict(edges=list(pair),site=site,best_each=entry))
        if progress and (i+1)%7==0:print('verified',i+1,'of',len(pairs),flush=True)
    ensure(count==49*NWORD*20 and best_for_all==found['best'],'observations')
    ensure(len(all_complete)==found['complete']==1,'count of complete sets')
    selected=all_complete[0]
    ensure(all(selected[k]==found[k] for k in ('edges','length','delay','words')),'word selection')
    return dict(sha=sha(data),bytes=len(data),pairs=len(pairs),words=49*NWORD,answers=count*16,
                best_each=max_each,best_by_stone=perstone,full=selected,detail=results)
def program(vocab,word):
    return [vocab['edges'][int(i)] for i in format(word,'0%db'%vocab['length'])]
def trace(field,actions,delay):
    states=[field]
    for e in actions:
        for _ in range(2):states.append(lift(states[-1],e))
    for _ in range(delay):states.append(tick(states[-1]))
    return states
def scalar(sea,vocab):
    baseline=memory_phases(sea)
    cycles=[min(baseline[j:j+4]) for j in range(0,16,4)]
    out=[]
    for m,code in enumerate(vocab['words']):
        actions=program(vocab,code)
        erased=trace(blank(sea),actions,vocab['delay'])[-1]
        restore=0
        outcomes=[set() for _ in range(4)]
        distinct=set()
        for i,state in enumerate(baseline):
            result=trace(state,actions,vocab['delay'])[-1]
            ensure((result[59]==1)==bool(m>>(i//4)&1),'pointwise truth table')
            ensure(all((v>=0)==bool(sea>>k&1) for k,v in enumerate(result)),'terrain')
            _,period=orbit(result,0)
            signature=min(period)
            restore+=signature==cycles[i//4]
            outcomes[i//4].add(signature)
            distinct.add(signature)
        out.append(dict(mask=m,word=code,path=[move_name(sea,e) for e in actions],
                        responses=''.join(str(m>>i&1) for i in range(4)),
                        erased=int(erased[59]==1),same_cycle=restore,
                        post_cycles=len(distinct),all_histories_distinguishable=disjoint(outcomes)))
    return out
def local(san=False):
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'proof'
        args=['clang','-O2' if san else '-O3','-Wall','-Wextra','-Werror','-Wno-unused-function']
        if san:args+=['-fsanitize=address,undefined','-fno-omit-frame-pointer']
        sp.run([*args,str(ROOT/'late_proof.c'),'-o',str(exe)],check=True)
        return sp.check_output([exe])
def certification(data,progress=False):
    audit=scan(data,True,progress)
    audit['play']=scalar(scenery()[0],audit['full'])
    return audit
if __name__=='__main__':
    data=local('--san' in sys.argv)
    result=certification(data,True)
    if '--save' in sys.argv:
        FOREVER.mkdir(exist_ok=True)
        save(FOREVER/'exploration.json',result)
    print({k:v for k,v in result.items() if k not in ('play','detail')})
    print('restored',sum(r['same_cycle'] for r in result['play']),'out of 256 initial states')
