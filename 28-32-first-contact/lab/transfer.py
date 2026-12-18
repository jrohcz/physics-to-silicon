"""Replay an eight-byte program on the Mini, from the raw readings alone."""
from language import *
import rytmus
def replay_words(raw,record):
    words=rytmus.precti(raw)
    nt,n=struct.unpack_from('<2I',record)
    field=rytmus.zacatek()
    for i in range(nt+n):
        j=40+32*(i if i<nt else 66+i-nt)
        heat=struct.unpack_from('<h',record,j)[0]
        field,bit=rytmus.zeptej(field,words,int(heat>0))
        ensure(packed(field)==record[j+8:j+32],('different wet field',i))
        if i>=nt:ensure(bit==record[j+2],('different output',i))
    table,states=rytmus.odhal(words)
    return dict(raw=raw.hex(),inputs=nt+n,answers=n,states=states,table=table,
                meanings=rytmus.vyznam(table))
def transfer_all():
    slots=[]
    for i in range(8):
        path=BOOK/('%02d'%i)
        summary=get(path/'assessment.json')
        result=replay_words((path/'rytmus.bin').read_bytes(),(path/'speaker.bin').read_bytes())
        ok=all(expected(summary['law'],*map(int,s))==b for s,b in result['table'].items())
        ensure((summary['all_inputs']==32)==ok,'program behavior from eight bytes')
        result['learned']=ok
        slots.append(result)
    return dict(inputs=sum(v['inputs'] for v in slots),answers=sum(v['answers'] for v in slots),
                exact=sum(v['learned'] for v in slots),programs=slots)
if __name__=='__main__':
    d=transfer_all()
    if '--save' in sys.argv:save(BOOK/'transfer.json',d)
    print(d)
