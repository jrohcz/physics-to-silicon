"""Synthetic tests only, with clocks and temperatures substituted. A
failed test is never written to a real measurement directory."""
from judge28e import *
import random
def synthetic(san=False):
    book=get(FOREVER/'exploration.json')['full']
    alphabet=struct.pack('<4I16H',*book['edges'],book['length'],book['delay'],*sorted(book['words']))
    sea,_=scenery()
    surfaces=memory_phases(sea)
    rnd=random.Random(30131189)
    prior=b''.join(encode(w) for j in range(34) for w in rnd.sample(surfaces,16))
    successes=0
    with tempfile.TemporaryDirectory() as td:
        exe=compile_e(td,san)
        for index in range(17):
            n=64 if index==16 else 256
            seed=rnd.randrange(2**32)
            seq=[]
            for arm in (0,1):
                _,_,rows=learn_e(sea,alphabet,seed,arm,n//2,[0]*n)
                for word,wind,age,d,active,score,pad in rows:
                    early=int(active==((index>>wind)&1)) if arm==index%2 else rnd.randrange(2)
                    seq.append(11 if early else -7)
            output=sp.check_output([exe,str(seed),str(index)],
                input=alphabet+prior+struct.pack('<%di'%n,*seq))
            decisions,record=reconstruct_e(sea,alphabet,seed,index,seq,prior,output,False)
            replay_study(exe,seed,index,alphabet,prior,seq,output)
            if index!=16:
                ensure(decisions[index%2]['mask']==index and decisions[index%2]['score']==8,'law')
                successes+=1
    print('28E artificial observations only.',successes,'of 16 noiseless cases correct. Blanks left training unchanged.')
if __name__=='__main__':synthetic('--san' in sys.argv)
