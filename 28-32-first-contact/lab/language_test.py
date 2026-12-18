"""E28F end-to-end file format test. These are synthetic inputs in a
temporary folder, excluded from every hardware result and receipt."""
import random
from unittest.mock import patch
from judge28f import *
def hypothetical(folder,lab,idx,short=False):
    nt,n=(10,8) if short else (66,96)
    source=random.Random(4404+idx)
    law=idx%8
    q=[source.randrange(2) for _ in range(nt+n)]
    teacher=target(law,q)
    answers=[6 if v else -6 for v in teacher[nt:]]
    inp=[v for z in zip(q,teacher) for v in z][:2*nt]+q[nt:]
    climate=[6 if bit else -6 for bit in inp]
    record=native_f(codebook(lab),[(short,climate)])[0]
    idx=0xffffffff if short else idx
    reply=struct.pack('<6I162s162s96h4x',nt,n,law,idx,1,0,bytes(q),bytes(teacher),*(answers+[0]*(96-n)))
    write_new(folder/'speaker.bin',record)
    write_new(folder/'elder.bin',reply)
    st=get(BUILD/'soutok'/'build.json')
    secs=(2*nt+n)*1.2
    count=(2*nt+n)*48
    flags=(1<<31)|(42<<16)
    def synthetic():
        return [[flags,flags,0,0,0,210,210,0,0] for _ in range(count)]
    left,right=synthetic(),synthetic()
    def send(start,out,other,bit):
        begin=start+(3 if bit else 15)
        for k in range(3):
            out[begin+k][3]=10
            other[begin+k+1][5]=208
    for i,signal in enumerate(inp):
        send(i*48,right,left,signal)
        if i>=2*nt:send(i*48+24,left,right,teacher[i-nt])
    fake=dict(key=st['key'],job=42,sent=1,returned=1,late=0,late2=0,cut=0,cut2=0,flags=0,
              n=count,n2=count,elapsed=secs+.1,remote_id=2,topology=2,bsp=0,launch=0,kind=8,esu=16)
    save(folder/'request.json',dict(before=fake,job=42,image='soutok',image_sha=st['sha256'],
            op=153,a=st['key'],b=int(short),payload='',seconds=round(secs,2),
            notes=dict(plan=digest(PACT),dictionary=sha(lab),synthetic=True)))
    checks={}
    for stream,key in ((left,'shore.bin.z'),(right,'sky.bin.z')):
        raw=b''.join(struct.pack('<5I2H2I',*row) for row in stream)
        write_new(folder/key,zlib.compress(raw))
        checks[key]=sha(raw)
    save(folder/'receipt.json',dict(after=fake,readback=fake,sha=checks,synthetic=True))
    with patch('judge28f.machine_data',return_value=lab):
        result=evaluate_f(folder,True)
        ensure(result['from_sky']==[nt+n,0,nt+n] and result['from_shore']==[n,0,n],'temperature to bit')
        ensure(result['correct_water']==result['received']==n,'dialogue decoding')
        # A single changed response in the archived field must be rejected.
        changed=bytearray(record)
        changed[2154]^=1
        (folder/'speaker.bin').write_bytes(changed)
        try:evaluate_f(folder)
        except ValueError as exc:ensure('water or selection' in str(exc),'wrong reason')
        else:raise ValueError('failed to detect a changed output')
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)/'02'
        folder.mkdir()
        hypothetical(folder,native(46312),2)
        print('28F · umělá data a odhalení změněné odpovědi v pořádku')
