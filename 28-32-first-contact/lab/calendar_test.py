"""Synthetic tests of code paths ONLY, never a hardware result."""
from judge28c import *
from questions32 import scenery
import random,subprocess as sp,tempfile
def test_clock(exe):
    sea,_=scenery()
    actions=founders(sea)
    # Opposite stimuli and an oracle reader for a synthetic unit test.
    policy=actions[6]+256*actions[9]+65536*actions[6]
    for i,period in enumerate([24,36,48,60,24]):
        pilot=i==4
        n=20 if pilot else 240
        generator=random.Random(501+i)
        phase=generator.randrange(period)
        training=[]
        for j in range(2*n):
            # For XOR a single wet response means "awake".
            training.append((7 if (phase+j)%period<period//2 else -7,-9))
        # Future observations may be completely unrelated to predictions.
        for j in range(2*n):training.append((generator.randrange(-12,10),generator.randrange(-7,9)))
        raw=b''.join(struct.pack('<2i',*q) for q in training)
        blob=sp.check_output([exe,str(i),str(policy),str(int(pilot))],input=raw)
        # Native clock has no physical deadline, set one for schema validation.
        b=bytearray(blob)
        for part in range(2):struct.pack_into('<I',b,16+part*304+12,1)
        _,selection=verify_coast(sea,i,policy,pilot,training,b)
        prediction=selection[0]
        if not pilot:
            ensure(prediction['duration']==period and prediction['hits']==n,'noiseless annual clock')
            ensure(prediction['predictions']==[int(x>0) for x,_ in training[n:2*n]],'all future')
        # Alter every post-freeze observation without moving the precommit.
        for k in range(n,2*n):training[k]=(10,-4)
        blob2=sp.check_output([exe,str(i),str(policy),str(int(pilot))],
                     input=b''.join(struct.pack('<2i',*q) for q in training))
        ensure(blob[16:624]==blob2[16:624],'future leak')
        print('synthetic',i,'length',period,'selection',prediction['duration'],'history',prediction['hits'],flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'clocks'
        sp.run(['clang','-O3','-Wall','-Wextra','-Werror','-Wno-unused-function',
                *(['-fsanitize=address,undefined'] if '--san' in sys.argv else []),
                str(ROOT/'replay28c.c'),'-o',str(path)],check=True)
        test_clock(path)
