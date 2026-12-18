"""Synthetic dry runs. No M92p requests, files, people or fans."""
from judge28d import *
def tests(san=False):
    sea=parse32((RESULTS/'evolution'/'census.bin').read_bytes())[1]
    with tempfile.TemporaryDirectory() as d:
        exe=compile_d(d,san)
        for k in range(16):
            seed=(0x6a764f04+k*0xc38713a1)&0xffffffff
            weather=weather28d(seed)
            truth=encode_key(k)
            for mode in DURATION:
                lottery=262144+((seed//7)%262144)
                local=[180]*int(DURATION[mode]*40)
                if mode==1:
                    target=truth*2+'1'
                if mode==2:
                    target=''.join(truth[w] for w in weather)
                if mode!=3:
                    for j,ch in enumerate(target):
                        pos=400+1160*j+(480 if ch=='2' else 0)
                        local[pos+320:pos+480]=[200]*160
                data=sp.check_output([exe,str(mode),str(seed),str(lottery)],
                                      input=struct.pack('<%dH'%len(local),*local))
                raw=data[:264]
                result,pulses=physical_replay(sea,seed,mode,local,raw)
                ensure(data[264:]==pulses,'pulses')
                recheck_c(seed,mode,local,raw,pulses,exe)
                if mode==3:
                    target=imaged(2-int(((lottery>>i)^(lottery>>(i+1)))&1) for i in range(0,18,2))
                if mode==2:ensure(result['guessed_rule']==truth,'unexpected rule')
                if mode!=3:ensure(result['received']==target,'temperature')
                answers=truth if mode==2 else target
                for operator in (True,False):
                    record=dict(answers=answers,followed=True,timing_ok=True,operator=operator)
                    scored=score28d(mode,result,record)
                    ensure(scored['hits']==scored['total'] and scored['success'] is (True if operator else None),'positive test')
                    record['answers']=''.join('1' if c=='2' else '2' for c in answers)
                    scored=score28d(mode,result,record)
                    ensure(not scored['hits'] and not scored['threshold'],'negative test')
        local=[175]*(DURATION[2]*40)
        raw=sp.check_output([exe,'2','1','0'],input=struct.pack('<%dH'%len(local),*local))[:264]
        out,_=physical_replay(sea,1,2,local,raw)
        ensure(out['score']==0 and out['received']=='?'*20,'ties are not evidence')
    print('28D dry tests OK. 48 synthetic trials, 16 private rules, reversed labels, ties and future changes.')
if __name__=='__main__':tests('--san' in sys.argv)
