"""Actual mistake of 28F in ordinary rain. Read-only unless --collect.
A complete equality proof, not a fit to a sample of questions."""
from bench import *
import prestehovat as move
import kapka,preklad,dest,rytmus,rain_limit
from rain_twins import follow,pack,raw_rule
OUT=move.ECHO
F=OUT/'replay'
CODE=move.CODE
W=move.WORDS
SITE=21
EXAMPLES=['1111','00111','01011','001'+'1'*6,'010'+'1'*6,'001'+'1'*18,'010'+'1'*18,
          '0'+'1'*8,'1'*9]
def response(f):
    return int(f[SITE]!=1)
def decode(data,seq,skip=0):
    bits=''
    for x in seq:
        skip+=len(W[int(x)])
        bits+=str(1-((data[24*(skip-1)+SITE//8]>>(SITE%8))&1))
    return bits
def proof():
    best=get(OUT/'search.json')['best']
    ensure((CODE,*W)==(best['phase'],best['zero'],best['one']) and
           'F3' in best['absence'] and not best['preparation'] and not best['skip'],'chosen sites')
    paths=rytmus.precti(rain_limit.rhythm())
    # A vertex is a pair of different complete worlds.
    todo=[(rytmus.zacatek(),dest.KLID)]
    labels=[''];states=[dest.KLID];routes=[];rows=[]
    for i,(rock,water) in enumerate(todo):
        moves=[]
        for x in (0,1):
            after,y=rytmus.zeptej(rock,paths,x)
            r=follow(water,CODE,W[x])
            ensure(response(r)==y,'two worlds disagree')
            if r not in states:states.append(r)
            end=(after,r)
            if end not in todo:todo.append(end);labels.append(labels[i]+str(x))
            j=todo.index(end)
            moves.append(j)
            rows.append(dict(start=i,q=x,end=j,rain=states.index(r),out=y,test=labels[i]+str(x)))
        routes.append(moves)
    ensure(len(todo)==6 and len(states)==5,'unexpected common graph')
    transitions=[[states.index(follow(p,CODE,w)) for w in W] for p in states]
    ensure(transitions[0][1]!=0 and transitions[transitions[0][1]][1]==0,'return to calm')
    return dict(words=list(W),phase=CODE,site='F3',paths=labels,rock=[pack(t[0]).hex() for t in todo],
                rain=[pack(t).hex() for t in states],pairs=[states.index(t[1]) for t in todo],
                transitions=transitions,edges=rows,routes=routes)
def intervals(bits,transitions):
    # To re-enter, use only a suffix of the actual past. Grow it until
    # every possible earlier rain field would give the same total field.
    def sync(start,end):
        q=set(range(len(transitions)))
        for x in bits[start:end]:q={transitions[k][int(x)] for k in q}
        return len(q)==1
    i=0;out=[]
    while i<len(bits):
        b=i
        while b and not sync(b,i):b-=1
        e=i
        while e<len(bits) and len(move.weather(bits[b:e+1]))<=48:e+=1
        ensure(e>i,'cannot fit the overlap')
        out.append([b,i,e])
        i=e
    return out
def make_plan():
    p=proof()
    raw=(rain_limit.BOOK/'00'/'speaker.bin').read_bytes()
    signals=preklad.read_index(raw)
    groups=intervals(signals,p['transitions'])
    demos=EXAMPLES+[edge['test'] for edge in p['edges']]
    seqs=demos+[signals[b:e] for b,i,e in groups]
    return dict(plan=digest(rain_limit.PLAN),program=rain_limit.rhythm().hex(),
                search=digest(OUT/'search.json'),signals=signals,groups=groups,
                examples=EXAMPLES,seqs=seqs,packets=[move.packet(move.weather(s)) for s in seqs])
def check_decoded(plan,out,whole):
    raw=(rain_limit.BOOK/'00'/'speaker.bin').read_bytes()
    paths=rytmus.precti(rain_limit.rhythm())
    lookup=proof()
    # Packet-by-packet verification of every day, including padding.
    for s,b in zip(plan['packets'],out):ensure(kapka.graph(s)==b,'changed day')
    demos=[]
    for k,seq in enumerate(plan['seqs'][:len(EXAMPLES)+len(lookup['edges'])]):
        water=rytmus.zacatek();weather=move.weather(seq)
        y='';delay=0;node=0;empty=[]
        for j,c in enumerate(seq):
            water,v=rytmus.zeptej(water,paths,int(c))
            node=lookup['routes'][node][int(c)]
            delay+=len(W[int(c)])
            field=out[k][24*(delay-1):24*delay]
            ensure(field.hex()==lookup['rain'][lookup['pairs'][node]],'unseen transition')
            ensure(pack(water).hex()==lookup['rock'][node],'stone path')
            y+=str(v)
            if not any(field):empty.append(j+1)
        ensure(y==decode(out[k],seq),'different single site')
        if k<len(EXAMPLES):
            demos.append(dict(seq=seq,key=plan['packets'][k],days=len(weather),out=y,calm=empty))
    ensure(demos[0]['key']=='8d54aa' and demos[0]['out']=='0101' and demos[0]['calm']==[2,4],'trace')
    for j in (1,3,5):
        a,b=demos[j:j+2]
        ensure(len(a['seq'])==len(b['seq']) and a['seq'].count('1')==b['seq'].count('1') and
               all(x!=y for x,y in zip(a['out'][3:],b['out'][3:])),'different beginnings')
    # Reconstruct the one unbroken rain run. Overlaps must restore the
    # actual water, not merely the answer expected for the next question.
    bits=plan['signals'];weather=move.weather(bits)
    if whole:ref=b''.join(map(pack,raw_rule(CODE,weather)))
    else:
        f=dest.KLID;ref=bytearray()
        for x in weather:
            f=dest.den(f,CODE,int(x=='F'));ref.extend(pack(f))
    joined=bytearray()
    for (b,i,e),data in zip(plan['groups'],out[len(EXAMPLES)+len(lookup['edges']):]):
        prefix=sum(len(W[int(h)]) for h in bits[b:i])
        size=len(move.weather(bits[i:e]))
        if i:ensure(prefix and data[(prefix-1)*24:prefix*24]==joined[-24:],'interrupted replay')
        joined.extend(data[prefix*24:(prefix+size)*24])
    ensure(joined==ref,'not the same weather as uninterrupted local replay')
    found=decode(joined,bits)
    p=rytmus.zacatek();ans='';observed='';mistakes=[]
    for i,c in enumerate(bits):
        p,y=rytmus.zeptej(p,paths,int(c))
        ensure(pack(p)==raw[48+32*i:72+32*i],'original state')
        ans+=str(y)
        if i>=66:
            observed+=str(raw[42+32*i])
            target=1-int(bits[i-1] if c=='0' else bits[i-2])
            if int(found[i])!=target:mistakes.append(i)
    ensure(found==ans and found[66:]==observed,'changed one of the recorded choices')
    ensure(mistakes==[83,106,128,154],'mistakes changed')
    return dict(**move.meta(plan,out),proof=lookup,examples=demos,local=len(ans),
                measured=len(observed),errors=mistakes,days=len(weather),blocks=len(plan['groups']),
                biggest_overlap=max(i-b for b,i,e in plan['groups']),
                unbroken=sha(ref),answers=found)
def verify(save_it=False,native=False,san=False,whole=False):
    plan=make_plan()
    out=move.check(F,plan,get(move.FOLDER/'receipt.json')['utc'],native,san)
    r=check_decoded(plan,out,whole)
    for row in r['examples'][:5]:
        p=F/(row['key']+'.dest')
        if save_it:write_new(p,bytes.fromhex(row['key']))
        ensure(p.read_bytes().hex()==row['key'],'bad rain bytes')
    if save_it:save(F/'assessment.json',r)
    ensure(get(F/'assessment.json')==r,'changed response')
    return r
if __name__=='__main__':
    args=sys.argv[1:]
    if args==['--collect']:
        move.record(F,make_plan())
        print('Recorded, verifying full replay',flush=True)
        a=verify(True,True,True,True)
    else:a=verify(False,'--native' in args,'--san' in args,'--full' in args)
    print({k:v for k,v in a.items() if k not in ('proof','examples','answers')})
