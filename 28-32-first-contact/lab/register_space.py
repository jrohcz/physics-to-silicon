"""Independent one-cell-at-a-time reconstruction of E32E.
No C data enter the exploration. A vertex is a complete 64-place field."""
from bench import ensure,struct
from collections import Counter
import vlny
from functools import lru_cache
EVENTS=('BB','FB','BF','FF')
OPEN='L..L..L.L'+'.'*33
ENTRY=(vlny.SLOVO+'.'*7)*2+'.DD.LLL.D'+'.'*31
LENGTHS=Counter({'.':9,'L':4,'D':3})
def unpack_rhythm(word):
    seq=''.join('.LD?'[(word>>k)&3] for k in range(30,-1,-2))
    ensure(Counter(seq)==LENGTHS,('different rhythm',word,seq))
    return seq
def packed(field):
    return struct.pack('<3Q',*(sum(1<<j for j,v in enumerate(field) if v==phase)
                                     for phase in (1,2,3)))
def mapping(f):
    return tuple((f>>n)&3 for n in (6,4,2,0))
def compose(f,g):
    successor=mapping(g)
    return sum(successor[j]<<(6-2*i) for i,j in enumerate(mapping(f)))
def reach(available):
    paths={27:()}
    order=[27]
    for v in order:
        for i in available:
            s=compose(v,i)
            if s not in paths:
                paths[s]=paths[v]+(i,)
                order.append(s)
    return paths
class Tides:
    def __init__(self):
        # Explore from the four initial histories, including states reached
        # only by illicit rhythms. No number of steps is guessed here.
        self.fields=[vlny.minulost(history) for history in EVENTS]
        self.ids={w:i for i,w in enumerate(self.fields)}
        self.edges=[]
        def intern(w):
            if w not in self.ids:
                self.ids[w]=len(self.fields)
                self.fields.append(w)
            return self.ids[w]
        for field in self.fields:
            edge=[intern(vlny.krok(field))]
            for direction in 'LD':
                outgoing=vlny.pohyb(field,direction)
                edge.append(intern(vlny.pohyb(outgoing,direction)))
            self.edges.append(tuple(edge))
        self.output=[int(f[59]==1) for f in self.fields]
        self.loops=[]
        self.basin={}
        self.cycle={}
        for i in range(len(self.fields)):
            path=[]
            while i not in self.basin and i not in path:
                path.append(i)
                i=self.edges[i][0]
            if i not in self.basin:
                part=path[path.index(i):]
                self.cycle.update({n:len(self.loops) for n in part})
                self.loops.append(part)
            else:part=self.loops[self.basin[i]]
            self.basin.update({n:self.cycle[part[0]] for n in path})
        self.prepared=[self.go(i,ENTRY) for i in range(4)]
        self.lock=[self.go(i,OPEN) for i in self.prepared]
        ensure(len(set(self.lock))==4,'synchronization merged two stories')
        self.cls={}
        for cycle in self.loops:
            fixed=set(self.go(i,OPEN) for i in cycle)
            if len(cycle)<=32 and len(fixed)==1 and next(iter(fixed)) in self.lock:
                ident=self.lock.index(next(iter(fixed)))
                self.cls.update({i:ident for i in cycle})
        self.wait=[[e[0] for e in self.edges]]
        for k in range(7):
            half=self.wait[-1]
            self.wait.append([half[i] for i in half])
        old=vlny.dukaz()
        for i,storm in enumerate(EVENTS):
            for field in old[storm][1]:
                a=self.go(self.ids[field],ENTRY)
                ensure(a==self.prepared[i] and self.cls.get(a)==i,'input from any of the 44 states')
        self.tail=[self.idle(i,31) for i in range(len(self.edges))]
        self.final=[self.cls.get(i,-1) for i in self.tail]
    def go(self,i,seq):
        for letter in seq:i=self.edges[i]['.LD'.index(letter)]
        return i
    def idle(self,i,delay):
        ensure(0<=delay<=255,'pause length')
        k=0
        while delay:
            if delay&1:i=self.wait[k][i]
            delay>>=1;k+=1
        return i
    @lru_cache(maxsize=16384)
    def image(self,i):return packed(self.fields[i])
    @lru_cache(maxsize=16384)
    def process(self,i,word):
        q=self.go(i,OPEN)
        ensure(self.lock[self.cls[i]]==q,'alignment in graph')
        y=self.go(q,unpack_rhythm(word))
        end=self.tail[y]
        ensure(end in self.cls,'loaded program left memory')
        return end,self.output[y]
    def catalogue(self):
        edges=self.edges;table=self.final;out=self.output
        codes=bytearray()
        first={};single={};read={};count=0;all_cycles=set()
        def visit(nodes,dots,left,down,word):
            nonlocal count
            if left+dots+down:
                if dots:visit(tuple(edges[i][0] for i in nodes),dots-1,left,down,word*4)
                if left:visit(tuple(edges[i][1] for i in nodes),dots,left-1,down,word*4+1)
                if down:visit(tuple(edges[i][2] for i in nodes),dots,left,down-1,word*4+2)
                return
            t=bits=0
            for y in nodes:
                k=table[y]
                if k<0:
                    codes.extend(b'\xff\xff')
                    return
                t=t*4+k
                bits=bits*2+out[y]
            count+=1
            key=t*16+bits
            codes.extend(struct.pack('<H',key))
            first.setdefault(key,word)
            single.setdefault(t,word)
            if t==27:read.setdefault(bits,word)
            all_cycles.update(self.cycle[self.tail[i]] for i in nodes)
        visit(tuple(self.lock),9,4,3,0)
        ensure(len(codes)==800800,'wrong number of rhythms')
        return count,first,single,read,codes,all_cycles
@lru_cache(maxsize=1)
def field_space():return Tides()

def find_three(available):
    perm=sorted(i for i in available if len(set(mapping(i)))==4)
    fall=sorted(i for i in available if len(set(mapping(i)))==3)
    for k,i in enumerate(perm):
        for j in perm[k+1:]:
            if len(reach((i,j)))==24:
                for t in fall:
                    gen=(i,j,t)
                    if len(reach(gen))==256:return gen
    raise ValueError('no generating trio')
if __name__=='__main__':
    s=field_space()
    print(len(s.fields),len(s.loops),len(s.cls),flush=True)
    total,n,p,r,c,cycles=s.catalogue()
    print(total,len(n),len(p),len(r),len(cycles),len(reach(sorted(p))),find_three(p))
