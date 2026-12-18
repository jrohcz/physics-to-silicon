"""A second computation for 32F. Time schedules are derived directly from
the initial locations, without a numerical wave-loop simulator. The small
pond itself uses a different indexing convention than the x86 program."""
from itertools import product
from collections import Counter,deque
from bench import ensure,sha
import dest
N=17**4+16**4
SEA=sum(1<<(63-i) for i,v in enumerate(dest.KLID) if v!=-1)
MILD=(0,0,0)
def events(phases,echo):
    e=[0]*17
    for place,t in zip(dest.PRAMENY,phases):e[t]|=1<<(63-place)
    for_wind=[]
    for site in dest.KAPKY:
        s=e[:16]
        s[0]|=1<<(63-site)
        if echo:s[12]|=1<<(63-site)
        for_wind.append(tuple(s))
    return for_wind

def oracle(field,event):
    f,b,c=field
    for rain in event:
        n=(f<<8)|(f>>8)|((f<<1)&0xfefefefefefefefe)|((f>>1)&0x7f7f7f7f7f7f7f7f)|rain
        f,b,c=n&(SEA^(f|b|c)),f,b
    return (f,b,c)

def graph(phases,echo=True):
    # Visit pairs (last input, water), with a distinct vertex zero for
    # completely untouched water. Only the proof reads the last input.
    e=events(phases,echo)
    fields=[(-1,MILD)]
    ids={fields[0]:0}
    labels=[None]
    arcs=[]
    tab=[-1]*4
    bad=False
    for prev,w in fields:
        row=[]
        for today in (0,1):
            u=oracle(w,e[today])
            y=(u[0]>>4)&1
            if prev!=-1:
                k=prev*2+today
                if tab[k] not in (-1,y):bad=True
                tab[k]=y
            item=today,u
            vertex=ids.get(item)
            if vertex is None:
                vertex=ids[item]=len(fields);fields.append(item);labels.append(y)
            row.append(vertex)
        arcs.append(tuple(row))
    t=16 if bad else 8*tab[0]+4*tab[1]+2*tab[2]+tab[3]
    return t,len(fields)-1,arcs,labels

def suffix(arcs,labels):
    # Ordered synchronized pairs. Diagonal states can never dissociate.
    n=len(arcs)
    p={(a,b) for a in range(n) for b in range(n) if a!=b}
    k=0
    while True:
        follow=set()
        for a,b in p:
            for x,y in zip(arcs[a],arcs[b]):
                if x!=y:follow.add((x,y))
        k+=1
        if all(labels[x]==labels[y] for x,y in follow):return k
        if follow==p:return -1
        ensure(follow<p,'synchronized states')
        p=follow

def reset_paths(arcs,p):
    todo=deque([(p,'')]);seen=set()
    while todo:
        (a,b),word=todo.popleft()
        if (a,b) in seen or a==b:continue
        seen.add((a,b))
        yield (a,b),word
        for c,i in zip('BF',(0,1)):
            todo.append(((arcs[a][i],arcs[b][i]),word+c))

def witness(arcs,labels):
    # First B versus F. Look for an executable cycle returning the
    # ordered pair, not just for transient disagreement along one path.
    winner=None
    for (a,b),stem in reset_paths(arcs,arcs[0]):
        loop=None
        tail=None
        for (u,v),way in reset_paths(arcs,(a,b)):
            if labels[u]!=labels[v] and tail is None:tail=way
            for c,i in zip('BF',(0,1)):
                if (arcs[u][i],arcs[v][i])==(a,b) and loop is None:loop=way+c
        if loop and tail is not None:
            cost=(len(stem)+len(loop)+len(tail),len(tail),len(loop),stem,loop,tail)
            if winner is None or cost<winner:winner=cost
    return winner

def catalogue(codes):
    ensure(len(codes)==2*N,'number of records')
    setup=[Counter() for _ in range(6)]
    peaks=[0]*6
    memory=Counter();examples={};candidates=0;best=None
    full=bytearray();first={};valid=0;idx=0
    for base in (17,16):
        for ph in product(range(base),repeat=4):
            t,n,g,l=graph(ph,base==17)
            ensure(codes[2*idx]==t and codes[2*idx+1]==n,('catalogue',idx,ph,base,t,n))
            idx+=1
            group=ph.count(16) if base==17 else 5
            setup[group][t]+=1;peaks[group]=max(peaks[group],n)
            if group!=0:continue
            full.extend((t,n))
            code=''.join(format(a,'x') for a in ph)
            if t==16:
                depth=suffix(g,l)
                ensure(depth==-1 or depth>2,'dependence on the past')
                key='unbounded' if depth==-1 else str(depth)
                memory[key]+=1;examples.setdefault(key,code)
                if depth==-1:
                    candidate=witness(g,l)
                    if candidate:
                        candidates+=1
                        if best is None or (*candidate,code)<best:best=(*candidate,code)
            else:
                first.setdefault(t,code);valid+=1
    ensure(idx==N and len(first)==16,'all reactions available')
    hist=[[d[j] for j in range(17)] for d in setup]
    unambiguous=[sum(c>0 for c in h[:16]) for h in hist]
    specific=None
    if best:
        _,_,_,stem,loop,tail,word=best
        specific=dict(word=word,stem=stem,loop=loop,tail=tail)
    return dict(count=idx,peak=max(peaks),peaks=peaks,histogram=hist,meanings=unambiguous,
                valid=valid,full_sha=sha(full),representatives=[first[k] for k in range(16)],
                memory=dict(memory),witnesses=candidates,best=specific,examples=examples)
if __name__=='__main__':
    from pathlib import Path
    import sys
    p=Path(sys.argv[1]).read_bytes()
    print(catalogue(p[104:104+2*N]))
