"""E28F. Independent verification, including every candidate and all
bounds on the number of internal states. No network activity."""
from register32 import *
from itertools import product
from functools import lru_cache

BOOK=RESULTS/'language'
PACT=ROOT/'PLAN28F.md'
def expected(law,older,recent,question):
    # Reading unrelated to the 32E representation. The newest bit at the
    # input selects one of the older two. Which one depends on the dialect.
    back=(recent,older) if law%2 else (older,recent)
    inverted=bool(law&(4 if question else 2))
    return int(bool(back[int(question)])!=inverted)
def target(law,bits):
    return [0,0]+[expected(law,*bits[i-2:i+1]) for i in range(2,len(bits))]
def trans(key,m):
    return mapping(key//16)[m],(key>>(3-m))&1
def all_exact(law,pair):
    count=0
    for start,x,y,z in product(range(4),range(2),range(2),range(2)):
        current=start
        for bit in (x,y,z):current,answer=trans(pair[bit],current)
        count+=int(answer==expected(law,x,y,z))
    return count
def onebit(bits,want):
    # A two-state machine has four entries, each selecting a new state
    # and an output bit. Test every such table with both starting states.
    best=-1
    for table in product(range(4),repeat=4):
        for state in range(2):
            c=0
            for b,ideal in zip(bits,want):
                k=table[2*state+b]
                state=k>>1
                c+=int(ideal==(k&1))
            best=max(best,c)
    return best
@lru_cache(maxsize=1)
def signatures(alphabet):
    groups={}
    for key in alphabet:groups.setdefault(key//16,[]).append(key)
    return [(mapping(t),tuple(v)) for t,v in sorted(groups.items())]
def learn(dictionary,heat,teacher):
    # Group by transition before counting agreement. For any one pair
    # of transitions the entire path is common to every output pattern.
    # This differs from the direct 619 x 619 hardware race.
    best=-1
    nseen=ties=0
    sequence=list(zip(heat,teacher))
    groups=signatures(tuple(dictionary))
    for a,left in groups:
        for b,right in groups:
            hits=[0]*8
            x=0
            base=0
            for i,(signal,wish) in enumerate(sequence):
                if i>=2:
                    hits[4*signal+x]+=1 if wish else -1
                    base+=1-wish
                x=(b if signal else a)[x]
            def score(k,offset):
                return ((hits[offset] if k&8 else 0)+(hits[offset+1] if k&4 else 0)+
                        (hits[offset+2] if k&2 else 0)+(hits[offset+3] if k&1 else 0))
            right_scores=[(k,score(k,4)) for k in right]
            for j in left:
                first=base+score(j,0)
                for k,extra in right_scores:
                    nseen+=1
                    value=first+extra
                    if value>best:
                        best=value
                        pair=(j,k);ties=1
                    elif value==best:
                        ties+=1
                        if (j,k)<pair:pair=(j,k)
    ensure(nseen==len(dictionary)**2,'not all pairs')
    return pair,best,ties
def simulate(dictionary,climate,short=False):
    nt,n=(10,8) if short else (66,96)
    ensure(len(climate)==2*nt+n,'conversation samples')
    inp=[int(d>0) for d in climate]
    pair,best,ties=learn(dictionary,inp[:2*nt:2],inp[1:2*nt:2])
    s=field_space()
    field=s.prepared[0]
    memory=0
    lesson=bytearray(66*32)
    reply=bytearray(96*32)
    out=[];erased=[]
    for i,raw in enumerate(climate[:2*nt:2]+climate[2*nt:]):
        key=pair[raw>0]
        field,bit=s.process(field,dictionary[key])
        memory,pred=trans(key,memory)
        ensure(s.cls[field]==memory and bit==pred,'actual water and transition')
        image=s.image(field)
        if i<nt:
            struct.pack_into('<hh4x24s',lesson,i*32,raw,climate[2*i+1],image)
        else:
            struct.pack_into('<hBxI24s',reply,(i-nt)*32,raw,bit,75000,image)
            out.append(bit)
            erased.append(s.process(s.prepared[0],dictionary[key])[1])
    blob=struct.pack('<10I',nt,n,len(dictionary),*pair,best,ties,100000,1,0)+lesson+reply
    return blob,pair,out,erased
def make_packet(dictionary,items):
    words=struct.pack('<4096I',*(dictionary.get(i,0) for i in range(4096)))
    return words+b''.join(struct.pack('<I%dh'%len(d),int(short),*d) for short,d in items)
def native_f(dictionary,items,san=False):
    with tempfile.TemporaryDirectory() as td:
        binary=Path(td)/'language'
        compile_c('dialogue_test.c',binary,san)
        raw=sp.check_output([str(binary),str(len(items))],input=make_packet(dictionary,items))
        ensure(len(raw)==5224*len(items),'dialogue replay size')
        return [raw[i:i+5224] for i in range(0,len(raw),5224)]
def normalized_f(raw):
    nt,n=struct.unpack_from('<II',raw)
    ensure((nt,n) in ((10,8),(66,96)) and len(raw)==5224,'conversation size')
    edited=bytearray(raw)
    times=[]
    for j in range(-1,n):
        offset=28 if j<0 else 40+66*32+j*32+4
        value=struct.unpack_from('<I',raw,offset)[0]
        nominal=100000 if j<0 else 75000
        ensure(0<value<=nominal,'output too late')
        times.append(value)
        struct.pack_into('<I',edited,offset,nominal)
    return bytes(edited),times
def ideal_conversations(san=False):
    import random,rytmus
    dictionary=codebook(native(3481))
    items=[];labels=[]
    for j in range(9):
        short=j==8
        law=j%8
        total=10 if short else 66
        rng=random.Random(6511+j)
        q=[rng.randrange(2) for _ in range(total+(8 if short else 96))]
        answers=target(law,q)
        d=[(bit*2-1)*17 for pair in zip(q[:total],answers[:total]) for bit in pair]
        d+=[(x*2-1)*17 for x in q[total:]]
        items.append((short,d))
        labels.append((law,answers[total:]))
    # Include arbitrary training noise, ties and changes of unseen test inputs.
    for j in range(5):
        d=[rng.randint(-3,3) for _ in range(228)]
        items.append((False,d))
    n=len(items)
    for short,d in items[:]:
        t=20 if short else 132
        items.append((short,d[:t]+[-v for v in d[t:]]))
    replay=native_f(dictionary,items,san)
    exact=0
    for j,(short,d) in enumerate(items[:n]):
        expected_blob,pair,answers,erased=simulate(dictionary,d,short)
        ensure(replay[j]==expected_blob,'independent selection')
        ensure(replay[j][:2152]==replay[j+n][:2152],'future affected learning')
        if j<8:
            law,want=labels[j]
            ensure(all_exact(law,pair)==32 and answers==want,'clear language '+str(j))
            image=struct.pack('>II',*(dictionary[key] for key in pair))
            table,_=rytmus.odhal(rytmus.precti(image))
            ensure(all(expected(law,*map(int,k))==bit for k,bit in table.items()),'portable')
            exact+=1
    print('Syntetické jazyky',exact,'zkoušky včetně změny budoucnosti',len(replay))
if __name__=='__main__':ideal_conversations('--san' in sys.argv)
