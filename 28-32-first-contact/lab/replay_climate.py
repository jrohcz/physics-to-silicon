"""Replay the firmware on Mini with only the local core's measurement log.
All target labels, response logs, package temperatures, work, latency and
energy fields are excluded. Compare every selected movement and forecast."""
from judge28b import *
from calendar_trial import CLOCKS
import subprocess as sp,tempfile
def replay_paths(p,exe,second=False):
    cfg=get(p/'request.json')
    seed=cfg['a']
    v=samples(p,0)
    # Three consecutive 25ms blocks for each of the two evaporation windows.
    seq=[hit(v,t+27,5) for t in range(0,len(v),48)]
    raw=struct.pack('<%di'%len(seq),*seq)
    if second==2:
        cmd=[exe,str(seed),str(cfg['b']&0xffffff),str(cfg['b']>>24)]
        wanted=bytearray((p/'clocks.bin').read_bytes())
        for offset in (28,332):
            wanted[offset:offset+4]=bytes(4)
        # Change every value in both futures. Both sealed forecast sections
        # (index, water state, predictions) must stay byte-for-byte identical.
        n=len(seq)//8
        ensure(len(seq)==8*n and n in (20,240),'calendar size')
        replaced=list(seq)
        for base in (0,4*n):
            replaced[base+2*n:base+4*n]=[-1 if x>0 else 1 for x in seq[base+2*n:base+4*n]]
        changed=sp.check_output(cmd,input=struct.pack('<%di'%len(seq),*replaced))
        ensure(changed[:624]==wanted[:624] and changed[624:]!=wanted[624:],'future changed the past')
    elif second:
        cmd=[exe,str(seed),str(cfg['b']&127),str(cfg['b']>>7)]
        wanted=bytearray((p/'questions.bin').read_bytes())
        for offset in range(24+8,len(wanted),24):
            wanted[offset:offset+4]=bytes(4) # host has no physical deadline
    else:
        cmd=[exe,str(seed),str(cfg['b'])]
        wanted=(p/'inhabitants.day').read_bytes()
    got=sp.check_output(cmd,input=raw)
    ensure(got==wanted,('local replay',p.name,'size',len(got),len(wanted)))
    return dict(observations=len(seq),bytes=len(got),sha=sha(got))
def reproduce(second=False,sanitizer=False,partial=False):
    folder=(BANK,INQUIRY,CLOCKS)[second]
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/'climate'
        args=['clang','-O2' if sanitizer else '-O3','-Wall','-Wextra','-Werror','-Wno-unused-function']
        if sanitizer:args+=['-fsanitize=address,undefined','-fno-omit-frame-pointer']
        sp.run([*args,str(ROOT/('replay28.c','replay28b.c','replay28c.c')[second]),'-o',str(exe)],check=True)
        result={}
        for name in ['qualification']+['%02d'%j for j in range(8 if second==2 else 16)]:
            p=folder/name
            if partial and not (p/'assessment.json').is_file():continue
            result[name]=replay_paths(p,exe,second)
        return result
if __name__=='__main__':
    for b in (range(3) if '--all' in sys.argv else [0,1] if '--both' in sys.argv else
              [2 if '--seasons' in sys.argv else int('--inquiry' in sys.argv)]):
        output=reproduce(b,'--san' in sys.argv,'--partial' in sys.argv)
        print(('contact','inquiry','seasons')[b],len(output),'blocks including qualification',
              sum(x['observations'] for x in output.values()),'samples',
              sum(x['bytes'] for x in output.values()),'bytes')
        if '--save' in sys.argv:
            ensure(len(output)==(9 if b==2 else 17),'incomplete')
            save((BANK,INQUIRY,CLOCKS)[b]/'climate-replay.json',output)
