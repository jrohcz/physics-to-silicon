"""A proof for a6f5, a fixed map with two kinds of rain.
The 8-byte reader and the rain observer need not know the visitor's key."""
from itertools import product
from bench import ensure
import bezcasu,dest,rytmus
from rain_twins import pack
CODE='a6f5'
WORDS=('B','BFF')
TESTS=('0110','1001','01011100')
def weather(bits):
    return ''.join(WORDS[int(x)] for x in bits)

def packet(bits):
    w=weather(bits)
    ensure(0<len(w)<=48,'one test of at most 48 days')
    w+='B'*(-len(w)%8)
    return CODE+bytes(int(w[i:i+8].replace('B','0').replace('F','1'),2)
                      for i in range(0,len(w),8)).hex()

def continuous(w,full=False):
    """For full=True develop the entire cellular network, including
    unchanging links, four rings and the two finite initial rails."""
    raw=bytearray()
    pond=dest.KLID
    if full:adj,field=bezcasu.priprav(CODE,w)
    for symbol in w:
        pond=dest.den(pond,CODE,int(symbol=='F'))
        raw.extend(pack(pond))
        if full:
            for _ in range(16):field=bezcasu.krok(adj,field)
            ensure(tuple(field[:64])==pond,'uninterrupted local network')
    return bytes(raw)

def transition(pond,word):
    output=''
    for symbol in word:
        pond=dest.den(pond,CODE,int(symbol=='F'))
        output+=str(int(pond[59]==1))
    return pond,output

def proof():
    # The pair (a,b) is a proof label. It never enters the water update.
    q=[dest.KLID];history={dest.KLID:(0,0)};edges=[];rows=[]
    for pond in q:
        a,b=history[pond]
        v=[]
        for x,word in enumerate(WORDS):
            end,out=transition(pond,word)
            ensure(out==(str(a) if x==0 else f'{a}{b}{1-b}'),'unexpected crest')
            if end not in history:
                q.append(end);history[end]=(b,x)
            ensure(history[end]==(b,x),'history collision')
            v.append(q.index(end))
            rows.append(dict(start=q.index(pond),old=str(a)+str(b),word=word,
                             output=out,end=q.index(end)))
        edges.append(v)
        ensure(len(q)<=64,'closure too large')
    def target(p,s):
        for x in s:p=edges[p][x]
        return p
    scopes=[]
    for n in range(1,4):
        scopes.append({''.join(map(str,s)):sorted(set(target(k,s) for k in range(len(q))))
                       for s in product((0,1),repeat=n)})
    ensure(max(map(len,scopes[1].values()))>1 and
           max(map(len,scopes[2].values()))==1,'re-entry depth')
    check='00'+TESTS[-1]
    ensure(len({check[k:k+3] for k in range(8)})==8,'word coverage')
    ensure([packet(t) for t in TESTS]==['a6f536','a6f563','a6f5336c'],'fixed demonstrations')
    return dict(code=CODE,fields=[pack(v).hex() for v in q],edges=rows,scopes=scopes)

def decode(option,inputs,rain):
    # Stateless relabelling and observation, ignoring padding.
    short,day,reverse=option
    seq=[int(q)^short for q in inputs]
    words=bezcasu.rozdel(''.join(map(str,seq)),rain)
    return ''.join(str(int(w[0 if len(w)==1 else day-1])^reverse) for w in words)

def options():
    # Build the dictionary directly from the world, not a law number.
    observations={}
    for s in product('01',repeat=3):
        w=weather(s)
        observations[''.join(s)]=bezcasu.vypocet(CODE,w)
    table={}
    for option in product((0,1),(2,3),(0,1)):
        mapping={}
        for bits in observations:
            actual=''.join(str(int(b)^option[0]) for b in bits)
            mapping[bits]=int(decode(option,bits,observations[actual])[-1])
        table[option]=mapping
    ensure(len({tuple(d.values()) for d in table.values()})==8,'unique readers')
    return table

def translate(raw,opts):
    # This function gets only eight bytes and a dictionary of rain readings.
    learned,states=rytmus.odhal(rytmus.precti(raw))
    pick=[o for o in opts if opts[o]==learned]
    ensure(len(pick)<=1,'ambiguous reader')
    return (pick[0] if pick else None),learned,states

def laws(opts):
    # Independent naming check for the report. Not used for translation.
    from language import expected
    ids={}
    for key,table in opts.items():
        found=[law for law in range(8)
               if all(expected(law,*map(int,b))==v for b,v in table.items())]
        ensure(len(found)==1,'rain observer not in 28F')
        ids[key]=found[0]
    ensure(sorted(ids.values())==list(range(8)),'missing meaning')
    return ids

if __name__=='__main__':
    d=proof()
    print('Hladin',len(d['fields']),'přechodů',len(d['edges']))
    print(laws(options()))
