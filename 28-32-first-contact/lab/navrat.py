"""Round trips between the two independent portable programs.
No hardware call. The transfer endpoints read the previously measured fields."""
from bench import *
import most,dva,prestehovat as move,rain_limit,ozvena,rytmus,bezcasu,kapka
from rain_twins import pack
def check(save_it=False):
    proof=most.possibilities()
    ensure(tuple(bezcasu.PRIPRAVA)==move.PREP and tuple(bezcasu.OZVENA)==move.WORDS,'interpreter words')
    paths=rytmus.precti(rain_limit.rhythm())
    worlds=ozvena.proof()
    order=proof['target']['colors']
    total=0;returns=0;prefixes=0
    fields=proof['fields']
    # Reverse direction, including states not normally seen on the first run.
    by_code={}
    for v in proof['compatible']:
        water=dva.unpack(bytes.fromhex(fields[v]))
        label=bezcasu.moznosti(water)
        ensure(int(label,2)==proof['labels'][v],'two independent answers')
        restored=rytmus.navaz(paths,label)
        ensure(rytmus.par_odpovedi(restored,paths)==label,'reverse pair')
        where=worlds['rock'].index(pack(restored).hex())
        ensure(order[where]==int(label,2),'resumed in another class')
        by_code[label]=where
        for bit in (0,1):
            rock,y=rytmus.zeptej(restored,paths,bit)
            j=proof['next'][bit][v]
            ensure(y==ozvena.response(dva.unpack(bytes.fromhex(fields[j]))) and
                   int(rytmus.par_odpovedi(rock,paths),2)==proof['labels'][j],'lost in reverse')
        returns+=1
    # Compare both launchers after *each* of the 194 measured continuations.
    p=move.FOLDER
    plan=get(p/'requests.json')
    seals=move.received()
    unique={}
    counts=[0]*4
    for i,k in enumerate(seals):
        for j,s in enumerate(plan['questions']):
            entry=get(p/('%03d.json'%(2*i+j)))
            query='@'+format(k,'02b')+' '+s
            key,seq,start=kapka.prenos_packet(query)
            ensure(entry['request']==key and seq==s and start==format(k,'02b'),'user packet')
            got=bytes.fromhex(entry['fields'])
            if key not in unique:
                raw=kapka.rozbal(got)
                ensure(b''.join(map(pack,raw))==got,'unpack round trip')
                answers,code=bezcasu.odecti(seq,raw,3)
                unique[key]=answers,code
                spot=3+len(move.weather(seq))
                last=fields.index(pack(raw[spot-1]).hex())
                ensure(last in proof['compatible'] and proof['labels'][last]==int(code,2),'last field')
            answers,code=unique[key]
            water=rytmus.navaz(paths,start)
            target=''
            for bit in seq:
                water,y=rytmus.zeptej(water,paths,int(bit));target+=str(y)
            ensure(target==answers and rytmus.par_odpovedi(water,paths)==code,'terminal code')
            counts[int(code,2)]+=1
            total+=1
    # Generic @ support for all eight rhythms. Every full stone state
    # reachable from the default, with arbitrary wait steps, must retain
    # its two-bit meaning, and the next meaning must follow the same law.
    other=[]
    for i in range(8):
        raw=rain_limit.rhythm(i)
        system=rain_limit.reduced(raw);paths=rytmus.precti(raw)
        saved=[rytmus.navaz(paths,format(c,'02b')) for c in range(4)]
        todo=[rytmus.zacatek()]
        for state in todo:
            c=int(rytmus.par_odpovedi(state,paths),2)
            waiting=rytmus.vlny.krok(state)
            ensure(int(rytmus.par_odpovedi(waiting,paths),2)==c,'delay altered replies')
            if waiting not in todo:todo.append(waiting)
            for x in (0,1):
                q,y=rytmus.zeptej(state,paths,x)
                q2,y2=rytmus.zeptej(saved[c],paths,x)
                dest=system['next'][c][x]
                ensure(y==y2 and int(rytmus.par_odpovedi(q,paths),2)==dest and
                       int(rytmus.par_odpovedi(q2,paths),2)==dest,'future class')
                if q not in todo:todo.append(q)
            ensure(len(todo)<=128,'unbounded graph')
        other.append(len(todo));prefixes+=len(todo)
    r=dict(fields=returns,representatives=by_code,physical_endpoints=total,
           distinct=len(unique),final_counts=counts,with_waits=other,total=prefixes)
    if save_it:save(move.ECHO/'return.json',r)
    ensure(get(move.ECHO/'return.json')==r,'return comparison')
    return r
if __name__=='__main__':print(check('--save' in sys.argv))
