"""Independent local proofs for 32F/G. A full graph with explicit individual
cells is compared with the small scalar model driven at specified times."""
import bezcasu,dest
from bench import ensure,struct,sha
from collections import Counter
SPELL=('BBFFF','BFBFF','FBBFF','FFBBF')

def pack(field):
    return struct.pack('<3Q',*(sum(1<<j for j,v in enumerate(field) if v==phase)
                              for phase in (1,2,3)))

def follow(field,phases,weather):
    for x in weather:field=dest.den(field,phases,int(x=='F'))
    return field

def initial(phases,weather):
    return follow(dest.KLID,phases,weather)

def raw_rule(phases,weather):
    # This version runs the actual whole finite graph without a weather
    # calendar in its transition function. Inspect everything at each step.
    adj,w=bezcasu.priprav(phases,weather)
    L=len(weather)*16
    ensure(len(w)==128+2*L,'node count')
    pond=dest.KLID
    ring=w[64:128];pipes=w[128:]
    ensure(sum(x==1 for x in pipes)==len(weather),'one crest per event')
    out=[]
    for t in range(L):
        new=bezcasu.krok(adj,w)
        rain={dest.PRAMENY[s] for s,c in enumerate(phases) if int(c,16)==t%16}
        if t%16 in (0,12):rain.add(dest.KAPKY[int(weather[t//16]=='F')])
        pond=dest.zmena(pond,rain)
        ensure(new[:64]==list(pond),('whole graph vs calendar',phases,t))
        for i in range(4):
            q=ring[16*i:16*i+16]
            k=(t+1)%16
            ensure(new[64+i*16:80+i*16]==q[-k:]+q[:-k],'rotation')
        for side in range(2):
            expected=pipes[side*L+t+1:(side+1)*L]+[0]*(t+1)
            ensure(new[128+side*L:128+(side+1)*L]==expected,'linear wave propagation')
        w=new
        if t%16==15:out.append(tuple(w[:64]))
    ensure(not any(w[128:]) and w[64:128]==ring,'empty pipes, full loops')
    return out

def proof_g():
    coast=dest.KLID
    holds=[]
    for p in ('BB','FB'):
        w=initial('0039',p)
        ensure(follow(w,'0039','FB')==w,'holding cycle')
        ensure(raw_rule('0039',p+'FBFB')[-1]==w,'holding cell proof')
        holds.append(w)
    ensure([int(w[59]==1) for w in holds]==[1,0],'message in the first storm')
    binary=[initial('00b5',s) for s in ('BF','FF')]
    targets=[[0,1],[1,0],[1,1],[0,0]]
    ensure([int(w[59]==1) for w in binary]==[0,1],'two state code')
    records=[]
    for i,p in enumerate(('FBFF','FFFF')):
        w=initial('00b5',p)
        ensure(w==binary[i],'same state from both preparations')
        for j,s in enumerate(SPELL):
            ensure(len(s)==5 and s[-1]=='F' and s.count('B')==2,'identical amounts')
            v=follow(w,'00b5',s)
            ensure(v==binary[targets[j][i]],'one-bit transition')
            full=raw_rule('00b5',p+s)
            ensure(full[3]==w and full[-1]==v,'whole graph transition')
            records.append(dict(before=i,word=s,after=int(v[59]==1)))
    return dict(held=[pack(w).hex() for w in holds],
                states=[pack(w).hex() for w in binary],arcs=records)
def proof_f():
    hourly=dest.dukaz()
    arcs=0
    for code,(s,states,edges) in hourly.items():
        w=raw_rule(code,'BBFFBBFB')
        for i,j in enumerate('BFFBBFB',1):
            t=2*int('BBFFBBFB'[i-1]=='F')+int(j=='F')
            ensure(int(w[i][59]==1)==int(s[t]),'joint rolling response')
        arcs+=len(edges)
    a=bezcasu.priprav('60bd','BBFFBB')
    b=bezcasu.priprav('50bd','BBFFBB')
    ensure(a[0]==b[0] and a[1][:64]==b[1][:64] and a[1][80:]==b[1][80:],'only A6 differs')
    ensure(a[1][79:80]+a[1][64:79]==b[1][64:80],'one earlier')
    return dict(states=arcs//2,edges=arcs,programs=len(hourly))
if __name__=='__main__':
    print(proof_f())
    print(proof_g()['arcs'])
