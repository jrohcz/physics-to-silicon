"""The first part of PLAN-PRENOS.md. Read only the recorded water
and the actual eight bytes. No law, future question or teacher bit."""
from bench import *
from rain_twins import pack
import rytmus,vlny
OUT=RESULTS/'rain'/'echo'
PLAN=ROOT/'PLAN-PRENOS.md'
PAST=RESULTS/'language'/'00'
def unpack(b):
    front,mid,end=struct.unpack('<3Q',b)
    ensure(not ((front&mid)|(mid&end)|(front&end)),'overlapping waves')
    f=tuple(-1 if k<0 else ((front>>j)&1)+2*((mid>>j)&1)+3*((end>>j)&1)
            for j,k in enumerate(vlny.ZACATEK))
    ensure(pack(f)==b,'invalid stone state')
    return f
def past():
    raw=(PAST/'speaker.bin').read_bytes()
    ensure(len(raw)==40+162*32 and struct.unpack_from('<II',raw)==(66,96),'main speaker')
    return [unpack(raw[48+32*i:72+32*i]) for i in range(65,162)]
def pair(field,paths):
    # zeptej works with new tuples. Neither query mutates its input.
    return ''.join(str(rytmus.zeptej(field,paths,x)[1]) for x in (0,1))
def extract():
    raw=(PAST/'rytmus.bin').read_bytes()
    paths=rytmus.precti(raw)
    cases=past()
    bits=[pair(p,paths) for p in cases]
    ensure(len(bits)==97 and len(set(bits))==4,'boundary coverage')
    stream=''.join(bits)+'0'*6
    data=bytes(int(stream[i:i+8],2) for i in range(0,len(stream),8))
    return data,dict(program=sha(raw),fields=sha(b''.join(map(pack,cases))),
               plan=digest(PLAN),cuts=len(bits),distinct=len(set(cases)),
               counts={i:bits.count(i) for i in sorted(set(bits))},
               size=len(data),pad=6,sha=sha(data))
def verify(save_it=False):
    data,meta=extract()
    if save_it:
        write_new(OUT/'future.bin',data)
        seal=OUT/'sealed.json'
        if not seal.is_file():save(seal,dict(utc=now(),**meta))
    ensure((OUT/'future.bin').read_bytes()==data,'sealed bytes changed')
    record=get(OUT/'sealed.json')
    utc=record.pop('utc')
    ensure(utc>=get(RESULTS/'rain'/'speech'/'receipt.json')['utc'] and record==meta,'chronology or seal')
    return record
if __name__=='__main__':print(verify('--seal' in sys.argv))
